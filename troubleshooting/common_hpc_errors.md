# Common HPC Troubleshooting Scenarios

These are educational scenarios. Always follow the specific cluster's documentation and support procedures.

## 1. Job remains pending

**Possible causes:** requested resources are unavailable, account/partition constraints, job priority, or a dependency.

**What to check:**
```bash
squeue -j JOB_ID
scontrol show job JOB_ID
```
**Facilitator response:** explain that pending does not necessarily mean the job is broken. Read the pending reason and check local queue policies before changing the request.

## 2. Job fails with an out-of-memory (OOM) condition

**Possible causes:** input is larger than expected, data copies are created, or memory request is too low.

**What to check:** job state and memory accounting, if available through `sacct` or site monitoring tools.

**Facilitator response:** reproduce with a representative sample, inspect memory use, reduce unnecessary copies/chunk the workload, and request memory based on measured needs.

## 3. Python module not found

**Possible causes:** wrong environment activated, dependency not installed, or compute-node environment differs from login environment.

**What to check:**
```bash
which python
python --version
python -m pip show pandas
```
**Facilitator response:** verify the documented environment and install dependencies through the institution-approved method.

## 4. Input file not found

**Possible causes:** relative path assumes the wrong working directory, file was not transferred, or storage is not mounted.

**What to check:**
```bash
pwd
ls -lah
```
**Facilitator response:** confirm the approved storage location and use explicit paths where appropriate.

## 5. Job exceeds wall time

**Possible causes:** runtime estimate was too low, input grew, or performance changed.

**Facilitator response:** inspect logs and accounting, profile a representative run, optimize where appropriate, and request a justified wall time within site limits.

## Good support practice

Record the job ID, timestamp, command, environment, error text, and steps already attempted. Avoid requesting or copying sensitive data unnecessarily. Escalate infrastructure-level issues to the appropriate cluster administrators.
