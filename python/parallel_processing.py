#!/usr/bin/env python3
"""Compare a simple CPU-bound workload sequentially and with multiprocessing."""
import argparse
import math
import multiprocessing as mp
import os
import time

def compute_chunk(args):
    task_id, iterations = args
    # Deterministic arithmetic workload; output is used to verify consistency.
    total = 0.0
    for i in range(1, iterations + 1):
        total += math.sqrt(i + task_id)
    return task_id, total

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=int, default=8)
    parser.add_argument("--iterations", type=int, default=250000)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    if min(args.tasks, args.iterations, args.workers) < 1:
        parser.error("--tasks, --iterations, and --workers must all be positive")

    work = [(task_id, args.iterations) for task_id in range(args.tasks)]

    start = time.perf_counter()
    sequential = [compute_chunk(item) for item in work]
    sequential_seconds = time.perf_counter() - start

    start = time.perf_counter()
    with mp.Pool(processes=args.workers) as pool:
        parallel = pool.map(compute_chunk, work)
    parallel_seconds = time.perf_counter() - start

    # Compare results independent of task completion order.
    sequential_sorted = sorted(sequential)
    parallel_sorted = sorted(parallel)
    consistent = all(
        a[0] == b[0] and math.isclose(a[1], b[1], rel_tol=1e-12)
        for a, b in zip(sequential_sorted, parallel_sorted)
    )

    print(f"Available logical CPUs reported by OS: {os.cpu_count()}")
    print(f"Tasks: {args.tasks}; iterations per task: {args.iterations}")
    print(f"Workers: {args.workers}")
    print(f"Sequential elapsed time: {sequential_seconds:.3f} seconds")
    print(f"Parallel elapsed time:   {parallel_seconds:.3f} seconds")
    if parallel_seconds > 0:
        print(f"Sequential / parallel ratio: {sequential_seconds / parallel_seconds:.2f}x")
    print(f"Results consistent: {consistent}")
    print("Interpretation: small jobs may be slower in parallel because process startup")
    print("and coordination have overhead. Repeat tests and record the machine details.")

if __name__ == "__main__":
    mp.freeze_support()
    main()
