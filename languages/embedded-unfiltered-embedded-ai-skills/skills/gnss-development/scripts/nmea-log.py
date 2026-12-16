#!/usr/bin/env python3
"""Validate checksummed NMEA 0183 lines and summarize GGA/RMC fix indicators."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import stat

SENTENCE = re.compile(rb"\$([A-Z0-9]{5}(?:,[ -~]*)?)\*([0-9A-Fa-f]{2})")


def classify(raw):
    encoded = SENTENCE.fullmatch(raw)
    if not encoded or encoded[1].startswith(b"P") or b"*" in encoded[1] or len(raw) > 80:
        return "invalid_sentence", None
    checksum = 0
    for char in encoded[1]:
        checksum ^= char
    if checksum != int(encoded[2], 16):
        return "bad_checksum", None
    header, *fields = encoded[1].decode("ascii").split(",")
    header_type = header[-3:]
    if header_type == "GGA":
        if len(fields) < 14 or not re.fullmatch(r"[0-9]", fields[5]):
            return "invalid_gga_fields", header
        return "gga_fix_reported" if fields[5] != "0" else "gga_no_fix", header
    if header_type == "RMC":
        if len(fields) < 11 or fields[1] not in {"A", "V"}:
            return "invalid_rmc_fields", header
        return "rmc_valid" if fields[1] == "A" else "rmc_void", header
    return "checksum_valid_other", header


def summarize(args):
    if not stat.S_ISREG(args.path.stat().st_mode):
        raise ValueError("expected a regular file")
    counts, evidence = Counter(), []
    with args.path.open("rb") as stream:
        line = 0
        while raw := stream.readline(1025):
            line += 1
            if len(raw) > 1024:
                raise ValueError(f"line {line}: exceeds capture line limit of 1024 bytes")
            text = raw.rstrip(b"\r\n")
            if not text:
                continue
            kind, header = classify(text)
            counts[kind] += 1
            if (args.verbose or kind.startswith(("bad", "invalid"))) and len(evidence) < args.limit:
                evidence.append({"line": line, "result": kind, "sentence": header})
    if not counts:
        raise ValueError("no sentence records")
    return {"file": str(args.path), "counts": dict(counts), "evidence": evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--verbose", action="store_true", help="also include valid sentence evidence")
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
