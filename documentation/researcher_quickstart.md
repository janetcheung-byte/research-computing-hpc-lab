# Researcher Quick Start: From Dataset to HPC Job

This guide describes a typical workflow. Exact commands, storage locations, software modules, and policies vary by institution and cluster.

## Before using compute resources

Ask:
- What research question and computational task are you running?
- How large is the input dataset?
- Is the data public, sensitive, restricted, or identifiable?
- What software and version does the analysis require?
- Does the workload need one core or can it use multiple cores?
- What is the expected memory use and runtime?
- Where should inputs, outputs, and temporary files live?

Confirm the institution's data classification, storage, transfer, and compute policies before moving research data.

## Prepare and test

1. Organize the project and document dependencies.
2. Test the workflow on a small, approved sample.
3. Confirm input paths and expected outputs.
4. Make the analysis reproducible (fixed seeds, recorded package versions, clear logs).
5. Estimate CPU, memory, and runtime from a representative test.

## Submit and monitor (Slurm example)

```bash
sbatch hpc/research_job.sbatch
squeue -u "$USER"
```

After completion, inspect standard output/error logs and, where available:

```bash
sacct -j JOB_ID
```

If a job fails, capture the job ID, error message, command, environment details, and relevant log excerpt before troubleshooting.

## Close the loop

Explain what happened in plain language, record the resolution, and update the resource request if evidence shows it was too small or unnecessarily large.
