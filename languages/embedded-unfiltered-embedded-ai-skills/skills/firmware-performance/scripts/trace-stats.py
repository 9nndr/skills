#!/usr/bin/env python3
"""Measure packet delivery and latency from normalized offline traces."""
import argparse
import csv
import heapq
import json
import math
from pathlib import Path
import re
import stat

UINT = re.compile(r"[0-9]{1,18}")


def records(path, header):
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("expected a regular file")
    # This numeric CSV dialect has no quoting, comments or multiline cells.
    with path.open("rb") as stream:
        line = 1
        if stream.readline(4097).rstrip(b"\r\n").decode("ascii") != ",".join(header):
            raise ValueError(f"expected header {','.join(header)}")
        while raw := stream.readline(4097):
            line += 1
            if len(raw) > 4096:
                raise ValueError(f"line {line}: exceeds 4096 bytes")
            row, = csv.reader([raw.rstrip(b"\r\n").decode("ascii")], quoting=csv.QUOTE_NONE)
            if len(row) != len(header) or not all(UINT.fullmatch(cell) for cell in row):
                raise ValueError(f"line {line}: expected {len(header)} unsigned decimal columns")
            yield line, tuple(map(int, row))


def latency(args):
    entries = []
    for line, (value,) in records(args.path, ("latency_us",)):
        if len(entries) >= 1_000_000:
            raise ValueError("exact quantiles limited to 1,000,000 observations")
        entries.append((value, line))
    if not entries:
        raise ValueError("no latency observations")
    entries.sort()
    count = len(entries)
    total = sum(value for value, _ in entries)
    squared = sum(value**2 for value, _ in entries)
    peaks = heapq.nlargest(args.limit if args.verbose else 1, entries)
    return {"observations": count, "minimum_us": entries[0][0], "maximum_us": entries[-1][0],
            "mean_us": total / count, "population_stddev_us": math.sqrt(count * squared - total**2) / count,
            "nearest_rank_us": {f"p{p}": entries[(count * p + 99) // 100 - 1][0] for p in (50, 90, 95, 99)},
            "largest": [{"latency_us": value, "line": line} for value, line in peaks]}


def packets(args):
    next_seq = args.first_seq
    end = next_seq + args.sent
    seen = duplicates = payload = gap_count = 0
    prior_size = None
    gaps = []

    def record_gap(low, high, next_line):
        nonlocal gap_count
        if low < high:
            gap_count += 1
            if len(gaps) < (args.limit if args.verbose else min(3, args.limit)):
                gaps.append({"first_missing": low, "last_missing": high - 1, "next_record_line": next_line})

    for line, (seq, size) in records(args.path, ("seq", "payload_bytes")):
        if not args.first_seq <= seq < end or seq < next_seq - 1:
            raise ValueError(f"line {line}: sequence is unsorted or outside the declared send interval")
        if seq == next_seq - 1:
            if prior_size != size:
                raise ValueError(f"line {line}: duplicate sequence has a different payload size")
            duplicates += 1
            continue
        record_gap(next_seq, seq, line)
        next_seq = seq + 1
        prior_size = size
        payload += size
        seen += 1
    record_gap(next_seq, end, None)
    return {"sent": args.sent, "unique_received": seen, "duplicates": duplicates, "lost": args.sent - seen,
            "loss_percent": 100 * (args.sent - seen) / args.sent, "unique_payload_bytes": payload,
            "payload_bits_per_second": 8000 * payload / args.window_ms,
            "gap_ranges": gap_count, "gap_evidence": gaps}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    delays = commands.add_parser("latency", help="nearest-rank quantiles from latency_us CSV")
    delays.set_defaults(action=latency)
    delivery = commands.add_parser("packets", help="sequence gaps and goodput from numeric receiver CSV")
    delivery.add_argument("--first-seq", type=int, required=True)
    delivery.add_argument("--sent", type=int, required=True)
    delivery.add_argument("--window-ms", type=int, required=True)
    delivery.set_defaults(action=packets)
    for command in (delays, delivery):
        command.add_argument("path", type=Path)
        command.add_argument("--limit", type=int, default=10, help="maximum evidence rows")
        command.add_argument("--verbose", action="store_true", help="show more evidence rows")
        command.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 1000:
        parser.error("--limit must be in 1..1000")
    if args.command == "packets" and not (args.first_seq >= 0 and args.sent > 0
            and args.first_seq + args.sent <= 10**18 and 1 <= args.window_ms <= 10**18):
        parser.error("invalid sent sequence interval or receive window length")
    try:
        result = {"file": str(args.path), **args.action(args)}
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"{args.path}: {exc}\n")
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
