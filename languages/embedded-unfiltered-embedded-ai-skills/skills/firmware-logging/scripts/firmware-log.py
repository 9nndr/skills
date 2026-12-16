#!/usr/bin/env python3
"""Summarize normalized 'uptime_ms LEVEL COMPONENT message' firmware text logs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import stat

ROW = re.compile(rb"([0-9]{1,18})\s+(TRACE|DEBUG|INFO|WARN|ERROR|FATAL)\s+([A-Za-z0-9_.-]{1,64})(?:[ \t]+[^\r\n]*)?")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--component", help="filter severity and event counts to a component")
    parser.add_argument("--limit", type=int, default=10, help="maximum evidence rows")
    parser.add_argument("--verbose", action="store_true", help="include warning and clock-regression evidence")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 1000:
        parser.error("--limit must be in 1..1000")
    levels, evidence = Counter(), []
    invalid = regressions = count = 0
    previous = None
    try:
        if not stat.S_ISREG(args.path.stat().st_mode):
            raise ValueError("expected a regular file")
        with args.path.open("rb") as stream:
            line = 0
            while raw := stream.readline(65537):
                line += 1
                if len(raw) > 65536:
                    raise ValueError(f"line {line}: exceeds 64 KiB")
                if not raw.strip():
                    continue
                match = ROW.fullmatch(raw.rstrip(b"\r\n"))
                if not match:
                    invalid += 1
                    if len(evidence) < args.limit:
                        evidence.append({"line": line, "kind": "invalid_record"})
                    continue
                timestamp, level, component = match.groups()
                now = int(timestamp)
                regression = previous is not None and now < previous
                regressions += regression
                previous = now
                count += 1
                if args.component is not None and component.decode() != args.component:
                    continue
                levels[level.decode()] += 1
                if (level in {b"ERROR", b"FATAL"} or args.verbose and (regression or level == b"WARN")) and len(evidence) < args.limit:
                    evidence.append({"line": line, "uptime_ms": now, "level": level.decode(),
                                     "component": component.decode(), "clock_regressed": regression})
        if not count:
            raise ValueError("no recognized records")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{args.path}: {exc}\n")
    result = {"file": str(args.path), "recognized": count, "invalid": invalid,
              "clock_regressions": regressions, "matched_levels": dict(levels), "evidence": evidence}
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
