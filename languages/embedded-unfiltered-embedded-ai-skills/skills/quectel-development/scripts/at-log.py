#!/usr/bin/env python3
"""Summarize a sanitized, serialized Quectel AT capture with TX/RX prefixes."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import stat

TRANSMIT = re.compile(rb"AT(?:(\+[A-Z0-9_]{1,32})(?:[=?].*)?)?", re.IGNORECASE)
PLUS = re.compile(rb"(\+[A-Z0-9_]{1,32}):", re.IGNORECASE)
ERRORS = (b"+CME ERROR:", b"+CMS ERROR:")
URCS = {b"RING", b"NO CARRIER", b"BUSY", b"RDY", b"APP RDY"}


def summarize(args):
    if not stat.S_ISREG(args.path.stat().st_mode):
        raise ValueError("expected a regular file")
    pending, events = None, []
    totals = Counter()
    with args.path.open("rb") as stream:
        line = 0
        while raw := stream.readline(65537):
            line += 1
            if len(raw) > 65536:
                raise ValueError(f"line {line}: exceeds 64 KiB")
            if not raw.strip():
                continue
            direction, sep, data = raw.strip().partition(b" ")
            if not sep or direction not in {b"TX", b"RX"}:
                totals["invalid_row"] += 1
                continue
            upper = data.upper()

            def event(kind):
                totals[kind] += 1
                noteworthy = kind in {"error", "superseded", "open", "orphan_result"}
                if (noteworthy or args.verbose) and len(events) < args.limit:
                    record = {"line": line, "kind": kind}
                    if pending:
                        record.update(command=pending[0], tx_line=pending[1])
                    events.append(record)

            if direction == b"TX":
                if pending:
                    event("superseded")
                match = TRANSMIT.fullmatch(upper)
                name = (match[1] or b"AT").decode() if match else "unclassified"
                pending = (name, line)
                event("command")
            elif upper in {b"OK", b"ERROR"} or upper.startswith(ERRORS):
                if pending:
                    event("ok" if upper == b"OK" else "error")
                else:
                    event("orphan_result")
                pending = None
            elif TRANSMIT.fullmatch(upper):
                event("possible_echo")
            elif upper in URCS or PLUS.match(upper):
                event("unsolicited_or_response")
            else:
                event("other_rx")
        if pending:
            event("open")
    if not totals or sum(totals.values()) == totals["invalid_row"]:
        raise ValueError("no valid TX/RX rows")
    return {"file": str(args.path), "counts": dict(totals), "evidence": events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--verbose", action="store_true", help="include successful and ambiguous events")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 1000:
        parser.error("--limit must be in 1..1000")
    try:
        result = summarize(args)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{args.path}: {exc}\n")
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
