"""Load, preview, and validate a tabular dataset for the EDA skill.

Supports CSV, TSV, Excel (.xls/.xlsx), JSON (records or column-oriented), and
Parquet. Prints a structural preview (shape, dtypes, head) and a quick column
profile so the user can confirm the right file before running the full EDA.

Usage:
    python -m scripts.ingest_dataset path/to/data.csv
    python -m scripts.ingest_dataset data.xlsx --sheet Sheet1
    python -m scripts.ingest_dataset data.json --json-orient records
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from tools.statistical_engine import infer_column_kinds


def load_dataset(
    path: str | Path, sheet: str | None = None, json_orient: str = "records"
) -> pd.DataFrame:
    """Load a tabular dataset from a file path, by extension."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in {".csv"}:
        return pd.read_csv(path)
    if suffix in {".tsv", ".tab"}:
        return pd.read_csv(path, sep="\t")
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet or 0)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix == ".json":
        return pd.read_json(path, orient=json_orient)
    # Fallback: try CSV.
    return pd.read_csv(path)


def preview(df: pd.DataFrame) -> dict:
    """Return a structural preview of the dataset."""
    profiles = infer_column_kinds(df)
    return {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "column_kinds": {n: p.kind for n, p in profiles.items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
        "head": json.loads(df.head(5).to_json(orient="records", date_format="iso")),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load and preview a tabular dataset.")
    parser.add_argument("path", type=str, help="Path to the dataset file.")
    parser.add_argument("--sheet", type=str, help="Excel sheet name (optional).")
    parser.add_argument("--json-orient", default="records", help="JSON orient for read_json.")
    parser.add_argument("--out", type=str, help="Write the preview JSON to this path.")
    args = parser.parse_args(argv)

    try:
        df = load_dataset(args.path, args.sheet, args.json_orient)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR loading {args.path}: {exc}", file=sys.stderr)
        return 1

    pv = preview(df)
    text = json.dumps(pv, indent=2, default=str)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote preview to {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
