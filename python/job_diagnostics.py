
import argparse
import csv
import json
import os
import subprocess


def convert_memory_to_mb(memory):
    """Convert memory values such as 2G, 12000M, or 500K to MB."""

    if not memory or memory.upper() in ("N/A", "UNKNOWN"):
        return None

    memory = memory.strip().upper()

    units = {
        "K": 1 / 1024,
        "M": 1,
        "G": 1024,
        "T": 1024 * 1024
    }

    unit = memory[-1]

    if unit not in units:
        raise ValueError(f"Unsupported memory unit: {memory}")

    amount = float(memory[:-1])

    return amount * units[unit]


def convert_time_to_seconds(runtime):
    """Convert HH:MM:SS or MM:SS into seconds."""

    if not runtime or runtime.upper() in ("N/A", "UNKNOWN", "UNLIMITED"):
        return None

    parts = runtime.split(":")

    if len(parts) == 3:
        hours, minutes, seconds = map(int, parts)
        return hours * 3600 + minutes * 60 + seconds

    elif len(parts) == 2:
        minutes, seconds = map(int, parts)
        return minutes * 60 + seconds

    else:
        raise ValueError(f"Unsupported runtime format: {runtime}")


def load_slurm_jobs(job_id):
    """Retrieve a Slurm job and its associated job steps."""

    command = [
        "sacct",
        "--noheader",
        "--parsable2",
        "-j", job_id,
        "--format=JobIDRaw,JobName,State,Elapsed,Timelimit,AllocCPUS,ReqMem,MaxRSS"
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True
        )

    except FileNotFoundError:
        print("Error: sacct was not found.")
        print("Run this mode on a configured Slurm cluster.")
        return None

    except subprocess.CalledProcessError as error:
        print("Error retrieving Slurm accounting data:")
        print(error.stderr)
        return None

    jobs = []

    fields = [
        "JobID", "JobName", "State", "Elapsed",
        "Timelimit", "AllocCPUS", "ReqMem", "MaxRSS"
    ]

    for line in result.stdout.strip().splitlines():

        values = line.rstrip("|").split("|")

        if len(values) != len(fields):
            continue

        job = dict(zip(fields, values))

        if (
            job["JobID"] == job_id
            or job["JobID"].startswith(job_id + ".")
        ):
            jobs.append(job)

    return jobs


def find_highest_memory_record(job, step_jobs):
    """Find the highest available MaxRSS value across job records."""

    records = [job] + step_jobs

    highest_record = None
    highest_memory_mb = None

    for record in records:

        memory = record.get("MaxRSS", "")

        if not memory:
            continue

        memory_mb = convert_memory_to_mb(memory)

        if memory_mb is None:
            continue

        if (
            highest_memory_mb is None
            or memory_mb > highest_memory_mb
        ):
            highest_memory_mb = memory_mb
            highest_record = record

    return highest_record, highest_memory_mb


def analyze_job(job, time_limit, step_jobs=None):
    """Analyze a job and return a structured diagnostic report."""

    if step_jobs is None:
        step_jobs = []

    job_id = job["JobID"]
    state = job["State"].upper()
    elapsed = job["Elapsed"]

    # Calculate runtime utilization.
    elapsed_seconds = convert_time_to_seconds(elapsed)
    limit_seconds = convert_time_to_seconds(time_limit)

    if (
        elapsed_seconds is not None
        and limit_seconds is not None
        and limit_seconds > 0
    ):
        runtime_utilization = (
            elapsed_seconds / limit_seconds
        ) * 100
    else:
        runtime_utilization = None

    # Calculate requested memory.
    requested_memory = job.get("ReqMem", "").strip().upper()
    allocated_cpus = int(job.get("AllocCPUS") or 1)

    if requested_memory.endswith(("C", "N")):

        memory_type = requested_memory[-1]
        memory_value = requested_memory[:-1]

        requested_mb = convert_memory_to_mb(memory_value)

        if requested_mb is not None and memory_type == "C":
            requested_mb *= allocated_cpus

    else:
        requested_mb = None

    # Identify the highest recorded memory value.
    highest_record, actual_mb = find_highest_memory_record(
        job, step_jobs
    )

    if highest_record:
        max_memory = highest_record["MaxRSS"]
        memory_source = highest_record["JobID"]
    else:
        max_memory = "Unavailable"
        memory_source = "Unavailable"

    if (
        actual_mb is not None
        and requested_mb is not None
        and requested_mb > 0
    ):
        memory_utilization = (actual_mb / requested_mb) * 100
    else:
        memory_utilization = None

    # Build recommendations and diagnostic findings.
    memory_recommendations = []
    runtime_recommendations = []
    findings = []

    if memory_utilization is None:
        memory_recommendations.append(
            "Memory utilization could not be calculated."
        )

    elif memory_utilization >= 90:
        memory_recommendations.extend([
            "High memory utilization detected.",
            "Review application memory usage.",
            "Consider testing a higher memory allocation."
        ])

    elif memory_utilization >= 75:
        memory_recommendations.extend([
            "Memory utilization is elevated.",
            "Monitor future job executions."
        ])

    else:
        memory_recommendations.append(
            "No immediate memory pressure detected."
        )

    if "OUT_OF_MEMORY" in state or "OUT_OF_ME" in state:
        findings.extend([
            "Job encountered an out-of-memory condition.",
            "Review memory usage and application logs."
        ])

    elif "TIMEOUT" in state:
        findings.extend([
            "Job exceeded its allocated runtime.",
            "Review execution time and workload size."
        ])

    elif "FAILED" in state:
        findings.extend([
            "Job failed.",
            "Inspect application logs and exit status."
        ])

    elif "COMPLETED" in state:
        findings.append("Job completed successfully.")

    elif "PENDING" in state:
        findings.append(
            "Job is waiting for resources or scheduling."
        )

    else:
        findings.append(
            "Job state requires further investigation."
        )

    if "TIMEOUT" in state:
        runtime_recommendations.extend([
            "Job reached its allocated time limit.",
            "Review execution time and workload complexity.",
            "Consider optimizing the workload or testing a longer limit."
        ])

    elif runtime_utilization is None:
        runtime_recommendations.append(
            "Runtime utilization could not be calculated."
        )

    elif runtime_utilization >= 90:
        runtime_recommendations.extend([
            "Job used most of its allocated runtime.",
            "Monitor future executions."
        ])

    else:
        runtime_recommendations.append(
            "No immediate runtime concern detected."
        )

    # Build individual job-step details.
    step_details = []

    for step in step_jobs:
        step_details.append({
            "job_id": step["JobID"],
            "job_name": step["JobName"],
            "state": step["State"],
            "max_rss": step["MaxRSS"] or None
        })

    # Create the JSON-ready report.
    report = {
        "job_id": job_id,
        "job_name": job["JobName"],
        "state": state,
        "runtime": elapsed,
        "time_limit": time_limit,
        "allocated_cpus": allocated_cpus,
        "requested_memory": requested_memory,
        "maximum_recorded_memory": max_memory,
        "maximum_recorded_memory_mb": (
            round(actual_mb, 2) if actual_mb is not None else None
        ),
        "requested_memory_mb": (
            round(requested_mb, 2) if requested_mb is not None else None
        ),
        "memory_utilization_percent": (
            round(memory_utilization, 2)
            if memory_utilization is not None else None
        ),
        "runtime_utilization_percent": (
            round(runtime_utilization, 2)
            if runtime_utilization is not None else None
        ),
        "memory_record_source": memory_source,
        "job_steps": step_details,
        "memory_recommendations": memory_recommendations,
        "runtime_recommendations": runtime_recommendations,
        "diagnostic_findings": findings
    }

    # Display terminal report.
    print(f"Runtime Utilization: "
          f"{runtime_utilization:.2f}%"
          if runtime_utilization is not None
          else "Runtime Utilization: Unavailable")

    print(f"Memory Utilization: "
          f"{memory_utilization:.2f}%"
          if memory_utilization is not None
          else "Memory Utilization: Unavailable")

    print("\nResource Recommendations:")

    for recommendation in memory_recommendations:
        print(f"- {recommendation}")

    print("\nRuntime Recommendations:")

    for recommendation in runtime_recommendations:
        print(f"- {recommendation}")

    print("\n========== HPC JOB DIAGNOSTICS ==========")
    print(f"Job ID: {job_id}")
    print(f"Job Name: {job['JobName']}")
    print(f"Job State: {state}")
    print(f"Runtime: {elapsed}")
    print(f"Requested Memory: {requested_memory}")
    print(f"Maximum Recorded Memory: {max_memory}")
    print(f"Memory Record Source: {memory_source}")

    print("\nJob Step Memory Details:")

    if step_jobs:
        for step in step_jobs:
            print(
                f"- {step['JobID']}: "
                f"{step.get('MaxRSS') or 'Unavailable'}"
            )
    else:
        print("- No associated job steps found.")

    print("\nDiagnostic Findings:")

    for finding in findings:
        print(f"- {finding}")

    print("==========================================")

    return report


def export_json(reports, output_dir):
    """Export diagnostic reports to JSON files."""

    os.makedirs(output_dir, exist_ok=True)

    for report in reports:

        job_id = report["job_id"]
        filename = f"job_{job_id}_diagnostics.json"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=4)

        print(f"\nJSON report saved: {filepath}")


def main():

    parser = argparse.ArgumentParser(
        description="Analyze HPC job accounting records"
    )

    parser.add_argument(
        "--source",
        choices=["sample", "slurm"],
        default="sample",
        help="Choose sample data or real Slurm accounting"
    )

    parser.add_argument(
        "--input",
        default="sample_data/slurm_accounting.txt"
    )

    parser.add_argument(
        "--job-id",
        help="Job ID to analyze"
    )

    parser.add_argument(
        "--time-limit",
        help="Optional time limit override"
    )

    parser.add_argument(
        "--export-json",
        action="store_true",
        help="Export diagnostic results to JSON"
    )

    parser.add_argument(
        "--output-dir",
        default="results",
        help="Directory for exported JSON reports"
    )

    args = parser.parse_args()

    if args.source == "sample":

        with open(args.input, "r", newline="") as file:
            reader = csv.DictReader(file, delimiter="|")
            jobs = list(reader)

        if args.job_id:
            jobs = [
                job for job in jobs
                if (
                    job["JobID"] == args.job_id
                    or job["JobID"].startswith(args.job_id + ".")
                )
            ]

    else:

        if not args.job_id:
            parser.error("--job-id is required for Slurm mode")

        jobs = load_slurm_jobs(args.job_id)

        if jobs is None:
            return

    if not jobs:
        print("No matching job records found.")
        return

    # Group main jobs and associated steps.
    job_groups = {}

    for record in jobs:
        root_id = record["JobID"].split(".")[0]
        job_groups.setdefault(root_id, []).append(record)

    print(f"Analyzing {len(job_groups)} job(s).")

    reports = []

    for job_id, records in job_groups.items():

        main_job = next(
            (
                record for record in records
                if record["JobID"] == job_id
            ),
            None
        )

        if main_job is None:
            print(f"Skipping {job_id}: main job record not found.")
            continue

        step_jobs = [
            record for record in records
            if record["JobID"] != job_id
        ]

        time_limit = args.time_limit or main_job.get("Timelimit")

        if not time_limit:
            print(f"Skipping job {job_id}: missing time limit.")
            continue

        report = analyze_job(main_job, time_limit, step_jobs)
        reports.append(report)

    if args.export_json and reports:
        export_json(reports, args.output_dir)


if __name__ == "__main__":
    main()
