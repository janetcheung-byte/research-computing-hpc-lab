# HPC Resource Planning Notes

Resource requests should be based on evidence and local cluster policy, not guesswork.

| Resource | Questions to ask | Evidence to collect |
|---|---|---|
| CPU | Is the code single-threaded, multi-threaded, or multiprocessing? | Runtime tests; CPU utilization |
| Memory | How much data is loaded at once? Are copies created? | Peak memory from representative runs |
| Wall time | How long does a realistic test take? | Elapsed time plus a reasonable margin |
| Storage | How large are inputs, intermediate files, and outputs? | File sizes and temporary-space needs |
| GPU | Does the software actually use GPU acceleration? | Software requirements and test results |

## Example request in this project

The sample Slurm script requests one task, two CPUs, 4 GB memory, and ten minutes. These are illustrative starting values for a small demonstration only. They are not a recommendation for a real research workload.

## Important trade-offs

- More CPUs help only when the application can use them efficiently.
- More memory can prevent out-of-memory failures, but oversized requests may reduce scheduling flexibility.
- Wall-time estimates should be based on test runs and include a justified margin.
- Parallel workloads have communication and process-startup overhead.
- Cluster partitions, limits, fair-share policies, and priority rules are site-specific.

## Facilitator's approach

1. Understand the workload and data sensitivity.
2. Run or help the researcher run a small representative test.
3. Review runtime, memory, and CPU behavior.
4. Recommend a conservative, justified request within site policy.
5. Review completed-job accounting and refine the request.



## Practical Resource Planning Example

### Researcher Workload

A researcher requests:
- 32 CPUs
- 128 GB memory
- 48 hours of runtime

Initial workload measurements indicate:
- 2 CPUs are sufficient
- Approximately 4 GB memory is used
- Typical execution time is 15 minutes

### Recommended Initial Configuration

```bash
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:30:00
```

### Reasoning

The initial allocation is based on observed workload
requirements rather than excessive resource requests.

A runtime buffer is included to accommodate variation.

Actual resource requirements should be validated
using job accounting and monitoring data.

### Important Considerations

- Review CPU utilization.
- Review peak memory consumption.
- Check job execution time.
- Consider workload growth.
- Follow cluster partition and resource policies.
- Adjust requests based on observed usage.

