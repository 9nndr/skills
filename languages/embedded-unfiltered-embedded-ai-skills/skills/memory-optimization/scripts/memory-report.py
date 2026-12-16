#!/usr/bin/env python3
"""Inspect GNU ld maps, GCC stack usage files, and ELF load segments offline."""
import argparse
from collections import Counter
import heapq
import json
from pathlib import Path
import re
import stat
import struct
import sys

HEX = r"0x[0-9a-fA-F]{1,16}"
SECTION = re.compile(rf"^({HEX})\s+({HEX})(?:\s+load address\s+({HEX}))?\s*$")
REGION = re.compile(rf"^(\S+)\s+({HEX})\s+({HEX})(?:\s+([a-zA-Z!]+))?\s*$")
NAME = re.compile(r"^[A-Za-z_.$][\w.\-$]*$")
LIMIT = 100_000


def regular(path):
    info = path.stat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"{path}: expected a regular file")
    return info.st_size


def lines(path):
    regular(path)
    with path.open("rb") as stream:
        index = 0
        while raw := stream.readline(65537):
            index += 1
            if len(raw) > 65536:
                raise ValueError(f"{path}:{index}: record longer than 64 KiB")
            yield index, raw.decode("utf-8").rstrip("\r\n")


def covered(intervals):
    total = end = 0
    for start, stop in sorted(intervals):
        total += max(0, stop - max(start, end))
        end = max(end, stop)
    return total


def map_report(args):
    regions, sections = [], []
    memory = mapping = False
    pending = None
    skipped = 0
    skipped_lines = []

    def unmatched(source):
        nonlocal skipped
        skipped += 1
        if len(skipped_lines) < args.limit:
            skipped_lines.append(source)

    for number, line in lines(args.path):
        text = line.strip()
        if text == "Memory Configuration":
            memory = True
        if text == "Linker script and memory map":
            memory, mapping = False, True
        if memory and (match := REGION.fullmatch(text)):
            name, address, length, attributes = match.groups()
            if name != "*default*":
                if len(regions) >= 256:
                    raise ValueError("more than 256 map regions")
                regions.append({"name": name, "origin": int(address, 16), "length": int(length, 16),
                                "attributes": attributes, "line": number})
        if not mapping:
            continue
        if not text:
            continue
        match = None
        if pending:
            name, source = pending
            if line[0].isspace() and text.lower().startswith("0x"):
                match = SECTION.fullmatch(text) if NAME.fullmatch(name) else None
                if not match:
                    unmatched(source)
                pending = None
                if not match:
                    continue
            else:
                if name.startswith("."):
                    unmatched(source)
                pending = None
        if not match:
            if line[0].isspace():
                continue
            words = text.split(maxsplit=1)
            name, rest = words[0], words[1] if len(words) > 1 else ""
            source = number
            if not rest:
                pending = (name, source)
                continue
            if rest.startswith("=") or name in {"LOAD", "OUTPUT"}:
                continue
            if (rest[0].isdigit() or name.startswith((".", '"'))):
                match = SECTION.fullmatch(rest) if NAME.fullmatch(name) else None
                if not match:
                    unmatched(source)
        if match:
            if len(sections) >= LIMIT:
                raise ValueError("more than 100,000 output sections")
            vma, length = (int(field, 16) for field in match.groups()[:2])
            lma = int(match[3], 16) if match[3] else None
            sections.append({"name": name, "vma": vma, "size": length, "lma": lma, "line": source})
    if pending and pending[0].startswith("."):
        unmatched(pending[1])
    if not mapping or not (sections or skipped):
        raise ValueError("no supported GNU ld output-section rows found")
    assigned = set()
    for region in regions:
        origin, end = region["origin"], region["origin"] + region["length"]
        vma_ranges, lma_ranges = [], []
        for index, section in enumerate(sections):
            vma, lma, size = section["vma"], section["lma"], section["size"]
            if size and origin <= vma and vma + size <= end:
                vma_ranges.append((vma, vma + size))
                assigned.add(index)
            if size and lma is not None and origin <= lma and lma + size <= end:
                lma_ranges.append((lma, lma + size))
        region["vma_covered_bytes"] = covered(vma_ranges)
        region["explicit_lma_covered_bytes"] = covered(lma_ranges)
    unassigned = sum(section["size"] > 0 and index not in assigned for index, section in enumerate(sections))
    top = sections if args.verbose else heapq.nlargest(args.limit, sections, key=lambda s: s["size"])
    return {"path": str(args.path), "section_count": len(sections), "positive_size_unassigned_vma": unassigned,
            "coverage_complete": bool(regions) and skipped == 0 and unassigned == 0,
            "unparsed_section_count": skipped, "unparsed_section_lines": skipped_lines,
            "regions": regions, "sections": top}


def stack_report(args):
    counts = Counter()
    top = []
    sequence = 0
    for path in args.paths:
        for line, text in lines(path):
            if not text.strip():
                continue
            fields = text.rsplit("\t", 2)
            if len(fields) != 3 or not fields[0] or not re.fullmatch(r"[0-9]{1,18}", fields[1]):
                raise ValueError(f"{path}:{line}: expected name<TAB>bytes<TAB>qualifiers")
            name, size, qualifier = fields
            if qualifier not in {"static", "dynamic", "dynamic,bounded"}:
                raise ValueError(f"{path}:{line}: unsupported GCC qualifier: {qualifier}")
            counts[qualifier] += 1
            item = {"location": name, "bytes_reported": int(size), "qualifier": qualifier,
                    "file": str(path), "line": line}
            sequence += 1
            rank = (qualifier == "dynamic", int(size), -sequence, item)
            if args.verbose and sequence > LIMIT:
                raise ValueError("verbose summary limited to 100,000 stack rows")
            if args.verbose or len(top) < args.limit:
                heapq.heappush(top, rank)
            else:
                heapq.heappushpop(top, rank)
    if not counts:
        raise ValueError("no stack-usage records")
    return {"qualifiers": dict(counts), "functions": [item[-1] for item in sorted(top, reverse=True)]}


def elf_report(args):
    size = regular(args.path)
    with args.path.open("rb") as stream:
        ident = stream.read(16)
        if len(ident) != 16 or ident[:4] != b"\x7fELF" or ident[4] not in (1, 2) or ident[5] not in (1, 2) or ident[6] != 1:
            raise ValueError("expected a version 1 ELF32 or ELF64 file")
        wide = ident[4] == 2
        endian = "<" if ident[5] == 1 else ">"
        header = struct.Struct(endian + ("HHIQQQIHHHHHH" if wide else "HHIIIIIHHHHHH"))
        raw = stream.read(header.size)
        if len(raw) != header.size:
            raise ValueError("truncated ELF header")
        kind, machine, version, entry, offset, _, _, hsize, stride, count, _, _, _ = header.unpack(raw)
        row = struct.Struct(endian + ("IIQQQQQQ" if wide else "IIIIIIII"))
        if (version != 1 or hsize != 16 + header.size or count == 0xffff or count > 8192
                or (count and (offset < hsize or stride != row.size or offset + stride * count > size))):
            raise ValueError("invalid or unsupported ELF program-header table")
        if count:
            stream.seek(offset)
        loads = []
        for index in range(count):
            fields = row.unpack(stream.read(stride))
            if fields[0] != 1:
                continue
            if wide:
                _, flags, fileoff, vma, paddr, filebytes, membytes, align = fields
            else:
                _, fileoff, vma, paddr, filebytes, membytes, flags, align = fields
            if filebytes > membytes or (filebytes and fileoff + filebytes > size):
                raise ValueError(f"invalid PT_LOAD at program-header index {index}")
            loads.append({"index": index, "header_offset": offset + index * stride, "file_offset": fileoff,
                          "vma": vma, "paddr": paddr, "file_bytes": filebytes, "memory_bytes": membytes,
                          "flags": flags, "align": align})
    return {"path": str(args.path), "class_bits": 64 if wide else 32, "endianness": "little" if endian == "<" else "big",
            "type": kind, "machine": machine, "entry": entry, "load_segment_count": len(loads),
            "load_segments": loads if args.verbose else loads[:args.limit]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, action, help_text in (("map", map_report, "read a GNU ld text map"),
                                    ("stack", stack_report, "read GCC tab-separated .su files"),
                                    ("elf", elf_report, "inspect ELF program headers")):
        cmd = commands.add_parser(name, help=help_text)
        if name == "stack":
            cmd.add_argument("paths", type=Path, nargs="+")
        else:
            cmd.add_argument("path", type=Path)
        cmd.add_argument("--limit", type=int, default=10, help="number of detail rows in compact output")
        cmd.add_argument("--verbose", action="store_true", help="include all supported detail rows")
        cmd.add_argument("--json", action="store_true", help="emit JSON")
        cmd.set_defaults(run=action)
    args = parser.parse_args()
    if not 1 <= args.limit <= 1000:
        parser.error("--limit must be in 1..1000")
    try:
        result = args.run(args)
    except (OSError, ValueError, struct.error) as exc:
        parser.exit(1, f"{exc}\n")
    if args.json:
        print(json.dumps(result))
    else:
        for key, value in result.items():
            if isinstance(value, list):
                print(f"{key} ({len(value)} shown)")
                for item in value:
                    print(f"  {item}")
            else:
                print(f"{key} = {value}")


if __name__ == "__main__":
    main()
