#!/usr/bin/env python3
"""Decode supplied Cortex-M3/M4/M7 CFSR and HFSR values offline."""
import argparse
import json

CFSR = {
    0: "IACCVIOL", 1: "DACCVIOL", 3: "MUNSTKERR", 4: "MSTKERR",
    7: "MMARVALID", 8: "IBUSERR", 9: "PRECISERR", 10: "IMPRECISERR",
    11: "UNSTKERR", 12: "STKERR", 15: "BFARVALID",
    16: "UNDEFINSTR", 17: "INVSTATE", 18: "INVPC", 19: "NOCP",
    24: "UNALIGNED", 25: "DIVBYZERO",
}
HFSR = {1: "VECTTBL", 30: "FORCED", 31: "DEBUGEVT"}


def word(text):
    try:
        value = int(text, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a decimal or 0x-prefixed register value") from exc
    if not 0 <= value <= 0xffffffff:
        raise argparse.ArgumentTypeError("expected an unsigned 32-bit value")
    return value


def decode(value, layout):
    active = [name for bit, name in sorted(layout.items()) if value & (1 << bit)]
    known = sum(1 << bit for bit in layout)
    return {"value": f"0x{value:08x}", "flags": active, "uninterpreted": f"0x{value & ~known:08x}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True, choices=("cortex-m3", "cortex-m4", "cortex-m7"))
    parser.add_argument("--fpu", action="store_true", help="target implements floating-point lazy context")
    parser.add_argument("--cfsr", type=word, required=True)
    parser.add_argument("--hfsr", type=word)
    parser.add_argument("--mmfar", type=word)
    parser.add_argument("--bfar", type=word)
    parser.add_argument("--verbose", action="store_true", help="include bit tables")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.fpu and args.core == "cortex-m3":
        parser.error("Cortex-M3 does not implement an FPU")
    layout = CFSR | ({5: "MLSPERR", 13: "LSPERR"} if args.fpu else {})
    cfsr = decode(args.cfsr, layout)
    result = {"core": args.core, "cfsr": cfsr}
    if args.hfsr is not None:
        result["hfsr"] = decode(args.hfsr, HFSR)
    for register, bit in (("mmfar", 7), ("bfar", 15)):
        value = getattr(args, register)
        valid = bool(args.cfsr & (1 << bit))
        result[register] = {"valid_bit": valid, "captured_value": f"0x{value:08x}" if value is not None else None}
    if args.verbose:
        result["bit_tables"] = {"cfsr": layout, "hfsr": HFSR}
    print(json.dumps(result, indent=None if args.json else 2))


if __name__ == "__main__":
    main()
