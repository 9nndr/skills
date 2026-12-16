"""Run the full deterministic EDA pipeline on a dataset file and emit the
shared eda-report-artifact/v1 JSON report (plus optional rendered charts).

This is the local, no-LLM entry point. The skill harness (skills/main.md) does
the same thing and adds narrative synthesis on top.

Usage:
    python -m scripts.run_eda path/to/data.csv --out report.json
    python -m scripts.run_eda data.xlsx --sheet Sheet1 --render
    python -m scripts.run_eda data.csv --out report.json --validate
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scripts.ingest_dataset import load_dataset
from tools.pipeline import run_eda, save_artifact
from tools.schema_validator import validate_artifact


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the full EDA pipeline on a dataset.")
    parser.add_argument("path", type=str, help="Path to the dataset file.")
    parser.add_argument("--sheet", type=str, help="Excel sheet name (optional).")
    parser.add_argument("--json-orient", default="records", help="JSON orient for read_json.")
    parser.add_argument("--name", type=str, help="Friendly dataset name for the report.")
    parser.add_argument("--out", type=str, default="eda-report.json", help="Output artifact path.")
    parser.add_argument("--render", action="store_true", help="Render charts to assets/charts.")
    parser.add_argument(
        "--validate", action="store_true", help="Exit non-zero if the artifact is invalid."
    )
    parser.add_argument(
        "--charts-dir", type=str, help="Directory for rendered charts (defaults to assets/charts)."
    )
    parser.add_argument(
        "--report",
        type=str,
        default=None,
        help="Write a narrative report (md/html) to this path in addition to the artifact.",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    import logging

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    try:
        df = load_dataset(args.path, args.sheet, args.json_orient)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR loading {args.path}: {exc}", file=sys.stderr)
        return 1

    artifact = run_eda(
        df, name=args.name or Path(args.path).stem, source=args.path, render=args.render
    )
    out_path = save_artifact(artifact, args.out)
    print(f"Wrote EDA artifact to {out_path}")
    print(f"  rows={artifact['dataset']['n_rows']} cols={artifact['dataset']['n_columns']}")
    print(f"  flags={len(artifact['data_quality_flags'])} findings={len(artifact['key_findings'])}")
    print(f"  confidence={artifact['confidence']} frameworks={len(artifact['frameworks_cited'])}")

    if args.validate:
        errors = validate_artifact(artifact)
        if errors:
            print("Artifact INVALID:", file=sys.stderr)
            for e in errors:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print("Artifact VALID.")

    if args.report:
        from tools.report_writer import render_report

        fmt = "html" if str(args.report).lower().endswith((".html", ".htm")) else "markdown"
        text = render_report(artifact, fmt=fmt)
        Path(args.report).write_text(text, encoding="utf-8")
        print(f"Wrote narrative report to {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
