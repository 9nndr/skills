#!/usr/bin/env python3
"""Triage BitBake console output and task logs without executing any recipes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import stat

MARKER = re.compile(
    r"^(?P<level>ERROR|WARNING):\s*(?P<message>.*)$|"
    r"^(?P<source>.*?:[0-9]+(?::[0-9]+)?):\s*(?P<severity>fatal error|error|warning):\s*(?P<diagnostic>.*)$"
)
TASK = re.compile(r"\bTask \(([^()\r\n]{1,512})\) failed\b")


def summarize(args):
    if not stat.S_ISREG(args.path.stat().st_mode):
        raise ValueError("expected a regular file")
    buckets, counts = {}, Counter()
    with args.path.open("rb") as stream:
        line = 0
        while raw := stream.readline(65537):
            line += 1
            if len(raw) > 65536:
                raise ValueError(f"line {line}: exceeds 64 KiB")
            text = raw.decode("utf-8", errors="replace").strip()
            error = MARKER.match(text)
            if not error:
                continue
            detail = error.groupdict()
            message = detail["message"] if detail["message"] is not None else detail["diagnostic"]
            if task := TASK.search(message):
                group = "task_failed"
            elif message.startswith("Logfile of failure stored in:"):
                group = "task_log_hint"
            elif detail["severity"]:
                group = "compiler_warning" if detail["severity"] == "warning" else "compiler_error"
            else:
                group = detail["level"].lower()
            counts[group] += 1
            saved = buckets.setdefault(group, [])
            if len(saved) < args.limit:
                row = {"line": line}
                if args.raw:
                    row["text"] = message[:300]
                    if detail["source"]:
                        row["compiler_location"] = detail["source"][:300]
                    if group == "task_failed":
                        row["task"] = task[1]
                saved.append(row)
    shown = {group: rows if args.verbose else rows[:min(3, args.limit)] for group, rows in buckets.items()}
    return {"file": str(args.path), "counts": dict(counts), "evidence": shown,
            "recognized_markers": sum(counts.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--limit", type=int, default=10, help="maximum evidence rows per category")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--raw", action="store_true", help="include original excerpts and embedded paths, which may contain secrets")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be in 1..100")
    try:
        result = summarize(args)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{args.path}: {exc}\n")
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
