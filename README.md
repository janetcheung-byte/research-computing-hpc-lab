
# Research Computing: HPC Job Submission & Resource Optimization Lab

A hands-on portfolio project demonstrating how a research computing facilitator could help public-health researchers prepare computational workloads, understand HPC resource requests, use Slurm job submission concepts, compare sequential and parallel processing, and troubleshoot common job execution issues.

The project combines Python data analysis, multiprocessing benchmarks, Slurm batch scripting, simulated job scenarios, resource diagnostics, and cloud architecture documentation.

> **Important:** This is a learning simulation. The Slurm batch file is an example for a real Slurm-managed cluster; it is not proof that a cluster job was submitted or executed. Sample Slurm accounting records are simulated. Do not submit real or identifiable health information to this demo.

## Research scenario

A public-health researcher wants to summarize a dataset and run a CPU-intensive calculation. Their laptop is not the intended long-term platform for large research workloads.

A research computing facilitator helps the researcher understand the workflow, software environment, resource request, job logs, performance considerations, and troubleshooting steps.

This project demonstrates how to approach that support process.

## Repository contents

```text
research-computing-hpc-lab/
├── data/                       # Generated synthetic data
├── sample_data/                # Simulated Slurm accounting records
├── python/
│   ├── generate_data.py        # Creates reproducible synthetic observations
│   ├── data_analysis.py        # Summarizes synthetic data
│   ├── parallel_processing.py  # Sequential vs multiprocessing benchmark
│   ├── slurm_simulator.py      # Simulates common Slurm job outcomes
│   └── job_diagnostics.py      # Analyzes job resources and execution metrics
├── hpc/
│   └── research_job.sbatch     # Example Slurm batch submission
├── documentation/
│   ├── researcher_quickstart.md
│   ├── resource_planning.md
│   └── performance_benchmark.md
├── troubleshooting/
│   └── common_hpc_errors.md
├── cloud/
│   └── cloud_architecture.md
├── logs/                       # Job output and error logs
├── results/                    # Analysis summaries and diagnostic JSON reports
└── requirements.txt
```

## 1. Set up the environment

Recommended learning environment: Ubuntu Linux (a local Ubuntu installation, WSL2, or a university-approved Linux environment).

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## 2. Generate the synthetic dataset

From the repository root:

```bash
python python/generate_data.py --rows 50000 --output data/public_health_synthetic.csv
```

The generator uses a fixed random seed by default so the dataset can be recreated consistently.

## 3. Run the analysis

```bash
python python/data_analysis.py \
  --input data/public_health_synthetic.csv \
  --output data/analysis_summary.json
```

The script validates expected columns, reports descriptive statistics, and writes a JSON summary.

## 4. Compare sequential and parallel processing

```bash
python python/parallel_processing.py --tasks 8 --iterations 250000 --workers 2
```

The benchmark compares sequential and multiprocessing execution.

The benchmark is a teaching demonstration, not a rigorous performance study. Results depend on the machine, background load, process startup overhead, and CPU availability. More workers do not always make a job faster.

See `documentation/performance_benchmark.md` for recorded benchmark results and interpretation.

## 5. Understand the Slurm example

Review `hpc/research_job.sbatch`.

On an actual Slurm cluster, after adapting paths, account names, partitions, and resource limits to local documentation, a user might submit it with:

```bash
sbatch hpc/research_job.sbatch
squeue -u "$USER"
```

Other useful commands:

```bash
sacct -j JOB_ID
scancel JOB_ID
```

**Do not run `sbatch` on an ordinary laptop unless Slurm is installed and configured.** Most local machines do not have a Slurm controller.

## 6. Simulate common job outcomes

The project includes `python/slurm_simulator.py`, which demonstrates common job execution scenarios such as:

- Successful completion
- Failed jobs
- Out-of-memory conditions
- Timeouts
- Pending jobs

This allows users to explore troubleshooting concepts without requiring access to a live Slurm cluster.

## 7. Analyze HPC job resources and diagnostics

The `python/job_diagnostics.py` tool analyzes Slurm-style accounting records and generates diagnostic recommendations.

### Features

- Analyzes job state, runtime, time limit, allocated CPUs, and requested memory.
- Calculates memory and runtime utilization.
- Interprets per-node (`n`) and per-CPU (`c`) memory requests.
- Examines associated job steps, including batch and application steps.
- Identifies the job or step with the highest recorded memory usage.
- Provides recommendations for memory pressure, timeouts, and failed jobs.
- Exports structured diagnostic reports as JSON.

### Run a diagnostic

Analyze a simulated job:

```bash
python python/job_diagnostics.py --source sample --job-id 12345
```

Export the diagnostic report:

```bash
python python/job_diagnostics.py --source sample --job-id 12345 --export-json
```

The JSON report is saved in the `results/` directory.

### Example diagnostic scenarios

| Job ID | Scenario | Diagnostic outcome |
|---|---|---|
| 12345 | Out of memory | High memory utilization and memory recommendations |
| 12346 | Completed | Normal resource utilization |
| 12347 | Timeout | Runtime limit reached |
| 12348 | Failed | Review application logs and exit status |
| 12350 | Completed with job steps | Identifies highest-memory job step |

### Example output

For job `12350`, the tool identifies the application step `12350.0` as having the highest recorded memory usage.

```text
Runtime Utilization: 50.00%
Memory Utilization: 85.45%

Memory Record Source: 12350.0

Job Step Memory Details:
- 12350.batch: 2500M
- 12350.extern: 100M
- 12350.0: 3500M

Diagnostic Findings:
- Job completed successfully.
```

### Slurm integration

The diagnostic tool includes an optional integration with Slurm's `sacct` command:

```bash
python python/job_diagnostics.py --source slurm --job-id JOB_ID
```

This mode requires access to a configured Slurm environment. The integration has not been tested against a production cluster.

The sample accounting records are simulated for local development and testing. Diagnostic utilization percentages are indicators, not definitive explanations of job behavior. They should be interpreted alongside application logs and the cluster's accounting configuration.



## Future development

- Test the workflow on a university-approved training Slurm cluster.
- Validate the `sacct` integration using real cluster accounting records.
- Expand diagnostics to support additional accounting configurations and multi-node jobs.
- Add screenshots or a short screen recording demonstrating the project.

## Disclaimer

All data and accounting records generated for this project are synthetic and intended only for demonstration. This project is not a clinical tool and does not make medical claims.
