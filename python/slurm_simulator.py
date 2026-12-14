
import argparse
import time

def main():
    parser = argparse.ArgumentParser(
        description="Simulate a basic Slurm job lifecycle"
    )

    parser.add_argument("--job-id", default="12345")

    parser.add_argument(
        "--scenario",
        choices=["success", "failure", "oom", "timeout", "pending"],
        default="success"
    )

    args = parser.parse_args()

    print(f"Job ID: {args.job_id}")
    print("Job submitted: PENDING (PD)")

    if args.scenario == "pending":
        print("Job state: PENDING (PD)")
        print("Reason: Resources")
        print("The cluster does not currently have enough")
        print("available resources to start this job.")
        print("Check the queue and cluster availability.")
        return

    time.sleep(1)

    print("Resources allocated: RUNNING (R)")

    time.sleep(1)

    if args.scenario == "success":
        print("Job state: COMPLETED (CD)")
        print("Exit code: 0:0")

    elif args.scenario == "failure":
        print("Job state: FAILED (F)")
        print("Exit code: 1:0")
        print("Check the error log for details.")

    elif args.scenario == "oom":
        print("Job state: OUT OF MEMORY")
        print("The job exceeded its available memory.")
        print("Review memory usage and resource requests.")

    elif args.scenario == "timeout":
        print("Job state: TIMEOUT (TO)")
        print("The job exceeded its time limit.")
        print("Review runtime and time allocation.")

if __name__ == "__main__":
    main()
