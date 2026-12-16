#!/usr/bin/env python3
"""Summarize normalized task runtime deltas and stack high-water evidence from CSV."""
import argparse
import csv
import heapq
import json
from pathlib import Path
import re
import stat

MAX_TASKS = 50000
NUMBER = re.compile(r"[0-9]{1,18}")


def analyze(args):
    if not stat.S_ISREG(args.path.stat().st_mode):
        raise ValueError("expected a regular file")
    seen, details = set(), []
    runtime = 0
    capacity = args.elapsed_ticks * args.cores
    with args.path.open(encoding="utf-8", newline="") as stream:
        bounded = iter(lambda: stream.readline(4097), "")

        def valid_lines():
            for number, row in enumerate(bounded, 1):
                if len(row) > 4096:
                    raise ValueError(f"line {number}: exceeds 4096 characters")
                yield row

        reader = csv.reader(valid_lines(), strict=True)
        if next(reader, None) != ["task", "runtime_ticks", "stack_free"]:
            raise ValueError("expected task,runtime_ticks,stack_free header")
        for row in reader:
            source = reader.line_num
            if len(row) != 3 or not row[0].strip() or not all(NUMBER.fullmatch(value) for value in row[1:]):
                raise ValueError(f"line {source}: invalid task, delta or stack watermark")
            name, ticks, free = row[0], int(row[1]), int(row[2])
            if ticks > args.elapsed_ticks:
                raise ValueError(f"line {source}: task runtime exceeds elapsed wall-clock ticks")
            if name in seen or len(seen) >= MAX_TASKS:
                raise ValueError(f"line {source}: duplicate task or more than {MAX_TASKS} tasks")
            seen.add(name)
            runtime += ticks
            details.append({"task": name, "line": source, "runtime_ticks": ticks,
                            "capacity_percent": 100 * ticks / capacity, "stack_free": free})
    if not seen or runtime > capacity:
        raise ValueError("empty snapshot or summed deltas exceed stated CPU capacity")
    return {"file": str(args.path), "tasks": len(seen), "stack_unit": args.stack_unit, "capacity_ticks": capacity,
            "reported_ticks": runtime, "unaccounted_ticks": capacity - runtime,
            "top_cpu": heapq.nlargest(args.limit, details, key=lambda row: row["runtime_ticks"]),
            "lowest_stack_free": heapq.nsmallest(args.limit, details, key=lambda row: row["stack_free"]),
            **({"all_tasks": details} if args.verbose else {})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--elapsed-ticks", required=True, type=int, help="wall-window ticks in the same counter units")
    parser.add_argument("--cores", required=True, type=int, help="cores covered by the window")
    parser.add_argument("--stack-unit", required=True, choices=("bytes", "words"))
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not (1 <= args.elapsed_ticks <= 10**18 and 1 <= args.cores <= 1024 and 1 <= args.limit <= 1000):
        parser.error("invalid elapsed counter, core count or detail limit")
    try:
        result = analyze(args)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"{args.path}: {exc}\n")
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
