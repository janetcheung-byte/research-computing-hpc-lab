#!/bin/bash
#
# Example Slurm batch script for a Slurm-managed research cluster.
# Adapt partition, account, paths, modules, and limits to the site's documentation.
#
#SBATCH --job-name=public-health-demo
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --time=00:10:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G

set -euo pipefail

echo "Job ID: ${SLURM_JOB_ID:-not-running-under-slurm}"
echo "Host: $(hostname)"
echo "Start: $(date)"
echo "Working directory: $(pwd)"

# On some clusters, use the site's module system, for example:
# module load python/3.x
# Do not assume module names; check local cluster documentation.

# Activate an environment prepared in an approved location.
# python -m venv "$HOME/venvs/research-demo"  # create once, outside the job
# source "$HOME/venvs/research-demo/bin/activate"

python --version

python python/data_analysis.py \
  --input data/public_health_synthetic.csv \
  --output "results/analysis_summary_${SLURM_JOB_ID:-local}.json"

echo "End: $(date)"
