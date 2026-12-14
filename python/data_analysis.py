#!/usr/bin/env python3
"""Summarize the synthetic public-health dataset."""
import argparse
import json
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "participant_id", "age", "bmi", "systolic_bp",
    "weekly_activity_minutes", "borough", "synthetic_outcome_flag"
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/public_health_synthetic.csv")
    parser.add_argument("--output", default="data/analysis_summary.json")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.exists():
        raise SystemExit(
            f"Input file not found: {source}. Run python python/generate_data.py first."
        )

    df = pd.read_csv(source)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise SystemExit(f"Dataset is missing required columns: {sorted(missing)}")

    numeric = df[["age", "bmi", "systolic_bp", "weekly_activity_minutes"]]
    summary = {
        "dataset": source.name,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_values_by_column": {
            key: int(value) for key, value in df.isna().sum().items()
        },
        "numeric_means": {
            key: round(float(value), 2)
            for key, value in numeric.mean().items()
        },
        "synthetic_outcome_flag_counts": {
            str(key): int(value)
            for key, value in df["synthetic_outcome_flag"].value_counts().sort_index().items()
        },
        "borough_row_counts": {
            str(key): int(value)
            for key, value in df["borough"].value_counts().sort_index().items()
        },
        "note": "Synthetic demonstration data only; not clinical or population estimates."
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"\nSaved summary to: {output.resolve()}")

if __name__ == "__main__":
    main()
