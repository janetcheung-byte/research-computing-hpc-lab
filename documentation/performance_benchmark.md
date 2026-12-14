# HPC Performance Benchmark Analysis

## Objective

Evaluate how multiprocessing affects execution time for a
CPU-bound computational workload.

## Test Environment

- Operating system: Windows
- Terminal: Git Bash
- Python: 3.11.18
- Environment: Conda (hpc-research)
- Logical CPUs reported by OS: 12
- Number of tasks: 8
- Iterations per task: 5,000,000
- Repetitions: 5 per worker configuration

## Benchmark Results

| Workers | Median Sequential (s) | Median Parallel (s) | Speedup |
|---|---:|---:|---:|
| 2 | 3.340 | 2.148 | 1.55x |
| 4 | 3.392 | 1.690 | 2.01x |
| 8 | 3.336 | 1.385 | 2.41x |

## Performance Efficiency

| Workers | Speedup | Efficiency |
|---|---:|---:|
| 2 | 1.55x | 77.7% |
| 4 | 2.01x | 50.2% |
| 8 | 2.41x | 30.1% |

Efficiency = Speedup / Number of Workers

## Key Findings

1. Parallel processing improved execution time for this workload.
2. Eight workers achieved the lowest median execution time.
3. Increasing workers produced diminishing performance gains.
4. Parallel efficiency decreased as worker count increased.
5. Small workloads may not benefit from multiprocessing overhead.

## Conclusion

The experiment demonstrates that resource allocation should
consider workload size, execution time, and parallel efficiency.

The best resource configuration is not necessarily the one
with the largest number of CPU workers.

## Limitations

- Tests were performed on a local Windows computer, not an HPC cluster.
- Results may vary due to background processes and system scheduling.
- Logical CPU count does not establish physical core availability.
- CPU utilization and memory consumption were not directly measured.
- Results should be validated on a representative HPC environment.

