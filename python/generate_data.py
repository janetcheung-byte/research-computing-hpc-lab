#!/usr/bin/env python3
"""Generate reproducible synthetic public-health observations."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=50000)
    parser.add_argument("--output", default="data/public_health_synthetic.csv")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.rows < 1:
        parser.error("--rows must be greater than zero")

    rng = np.random.default_rng(args.seed)
    age = rng.integers(18, 90, size=args.rows)
    bmi = np.clip(rng.normal(27, 5, size=args.rows), 15, 55).round(1)
    systolic_bp = np.clip(
        105 + 0.45 * (age - 18) + 0.55 * (bmi - 25) + rng.normal(0, 12, args.rows),
        85, 220
    ).round(1)
    activity_minutes = np.clip(rng.normal(150, 65, args.rows), 0, 500).round(0)
    regions = rng.choice(["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"],
                        size=args.rows)
    # Synthetic flag only; not a clinical diagnosis or risk score.
    outcome_flag = ((systolic_bp >= 140) | (bmi >= 30)).astype(int)

    df = pd.DataFrame({
        "participant_id": np.arange(1, args.rows + 1),
        "age": age,
        "bmi": bmi,
        "systolic_bp": systolic_bp,
        "weekly_activity_minutes": activity_minutes,
        "borough": regions,
        "synthetic_outcome_flag": outcome_flag,
    })

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    print(f"Created {len(df):,} synthetic rows: {output.resolve()}")
    print(f"Columns: {', '.join(df.columns)}")

if __name__ == "__main__":
    main()
