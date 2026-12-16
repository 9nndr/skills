#!/usr/bin/env python3
"""Offline engineering calculations using explicit, device-independent models."""

import argparse
from contextlib import closing
import json
import re
import stat
import sys
import zlib
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path


def nonnegative(text):
    """Parse a bounded decimal as an exact rational."""
    if len(text) > 100 or not re.fullmatch(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text):
        raise argparse.ArgumentTypeError("expected a decimal number")
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("expected a decimal number") from exc
    if value < 0 or abs(value.adjusted()) > 50 or abs(value.as_tuple().exponent) > 100:
        raise argparse.ArgumentTypeError("expected a nonnegative decimal within the supported precision and magnitude")
    return Fraction(value)


def positive(text):
    value = nonnegative(text)
    if not value:
        raise argparse.ArgumentTypeError("expected a positive decimal")
    return value


def natural(text):
    try:
        value = int(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a nonnegative integer") from exc
    if not 0 <= value <= 2**63 - 1:
        raise argparse.ArgumentTypeError("expected an integer from 0 through 2^63-1")
    return value


def bounded_integer(minimum, maximum):
    def parse(text):
        value = natural(text)
        if not minimum <= value <= maximum:
            raise argparse.ArgumentTypeError(f"expected an integer from {minimum} through {maximum}")
        return value
    return parse


def adjacent_counts(ideal_count, maximum):
    """Return legal counts immediately below and above a rational optimum."""
    floor = ideal_count.numerator // ideal_count.denominator
    return {min(max(1, count), maximum) for count in (floor, floor + 1)}


def error_ppm(actual, target):
    return (actual - target) * 1_000_000 / target


def uart(args):
    scaled_clock = args.clock_hz * args.divisor_step_denominator / args.oversample
    maximum = int(args.max_divisor * args.divisor_step_denominator)
    minimum = args.divisor_step_denominator
    if maximum < minimum:
        raise ValueError("maximum divisor must be at least 1")
    ideal = scaled_clock / args.baud
    candidates = {max(minimum, count) for count in adjacent_counts(ideal, maximum)}
    count = min(candidates, key=lambda n: (abs(scaled_clock / n - args.baud), n))
    actual = scaled_clock / count
    return {
        "divisor": Fraction(count, args.divisor_step_denominator),
        "divisor_steps": count,
        "actual_baud": actual,
        "error_ppm": error_ppm(actual, args.baud),
        "within_budget": abs(error_ppm(actual, args.baud)) <= args.max_error_ppm,
    }


def timer(args):
    maximum_period = args.max_arr + 1
    if args.frequency_hz > args.clock_hz:
        raise ValueError("requested frequency exceeds the timer clock")
    if args.frequency_hz * (args.max_prescaler + 1) * maximum_period < args.clock_hz:
        raise ValueError("requested frequency is below the timer's modeled range")
    target_divider = args.clock_hz / args.frequency_hz
    # Compare neighbors because frequency (rather than divider) error is minimized.
    best = None
    for prescale in range(1, args.max_prescaler + 2):
        for period in adjacent_counts(target_divider / prescale, maximum_period):
            frequency = args.clock_hz / (prescale * period)
            score = (abs(frequency - args.frequency_hz), -period, prescale)
            if best is None or score < best:
                best = score
                actual = frequency
                winning_period = period
                winning_prescale = prescale
        # The exact match with the smallest prescale has the greatest period.
        if best[0] == 0:
            break
    result = {
        "prescaler": winning_prescale - 1,
        "arr": winning_period - 1,
        "frequency_hz": actual,
        "error_ppm": error_ppm(actual, args.frequency_hz),
    }
    if args.duty_percent is not None:
        if args.duty_percent > 100:
            raise ValueError("duty percent must be at most 100")
        compare = round(winning_period * args.duty_percent / 100)
        result.update(
            compare_ticks=compare,
            actual_duty_percent=Fraction(100 * compare, winning_period),
            full_period_compare=compare == winning_period,
        )
    return result


def adc(args):
    if args.input_v > args.reference_v:
        raise ValueError("input voltage exceeds the modeled reference")
    levels = 2**args.bits
    bin_width = args.reference_v / levels
    code = min(levels - 1, int(args.input_v / bin_width))
    return {
        "code": code,
        "maximum_code": levels - 1,
        "lsb_v": bin_width,
        "bin_lower_v": code * bin_width,
        "bin_upper_v": (code + 1) * bin_width,
    }


def bus(args):
    bits_per_byte = 8 if args.protocol == "spi" else 9
    wire_cycles = (args.payload_bytes + args.overhead_bytes) * bits_per_byte + args.extra_clocks
    seconds = wire_cycles / args.clock_hz + args.gap_us / 1_000_000
    return {
        "clock_cycles_per_transaction": wire_cycles,
        "transaction_s": seconds,
        "payload_bytes_per_s": args.payload_bytes / seconds,
    }


def state(text):
    fields = text.split(",")
    if len(fields) != 2:
        raise argparse.ArgumentTypeError("enter duration_ms,current_mA")
    return positive(fields[0]), nonnegative(fields[1])


def power(args):
    elapsed = sum(duration for duration, _ in args.state)
    charge_mams = sum(duration * current for duration, current in args.state)
    average_ma = charge_mams / elapsed
    result = {
        "cycle_ms": elapsed,
        "average_ma": average_ma,
        "charge_mah_per_cycle": charge_mams / 3_600_000,
    }
    if args.voltage_v is not None:
        result["average_mw"] = average_ma * args.voltage_v
        result["energy_mj_per_cycle"] = charge_mams * args.voltage_v / 1000
    if args.capacity_mah is not None:
        result["ideal_life_h"] = args.capacity_mah / average_ma if average_ma else None
    return result


def divider(args):
    lower = args.lower_ohm
    if args.load_ohm is not None:
        lower = lower * args.load_ohm / (lower + args.load_ohm)
    current_a = args.input_v / (args.upper_ohm + lower)
    return {"output_v": current_a * lower, "source_current_ma": current_a * 1000}


def buffer(args):
    required_bytes = args.burst_bytes + args.rate_bytes_per_s * args.blackout_ms / 1000
    rounded_bytes = -(-required_bytes.numerator // required_bytes.denominator)
    return {
        "minimum_usable_bytes": rounded_bytes,
        "minimum_allocated_bytes": rounded_bytes + args.reserved_bytes,
    }


def checksum(args):
    require_regular_file(args.path)
    checksum_value = 0
    length = 0
    with args.path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            checksum_value = zlib.crc32(chunk, checksum_value)
            length += len(chunk)
    return {"bytes": length, "crc32": f"{checksum_value:08x}"}


def require_regular_file(path):
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f"{path}: expected a regular input file")


def size_report_rows(path):
    require_regular_file(path)
    with path.open("rb") as stream:
        consumed = 0
        number = 0
        while raw := stream.readline(65537):
            number += 1
            consumed += len(raw)
            if len(raw) > 65536 or consumed > 8 * 1024 * 1024:
                raise ValueError(f"{path}:{number}: size report exceeds 64 KiB per line or 8 MiB total")
            if text := raw.decode("utf-8").strip():
                yield number, text


def read_sections(path):
    """Read one GNU size -A -d report; reconcile rows against its total."""
    sections = {}
    total = None
    decimal = re.compile(r"[0-9]{1,20}")
    with closing(size_report_rows(path)) as rows:
        _, title = next(rows, (0, ""))
        _, header = next(rows, (0, ""))
        if not title.endswith(":") or header.split() != ["section", "size", "addr"]:
            raise ValueError(f"{path}: expected one 'size -A -d' report")
        for number, line in rows:
            fields = line.split()
            if total is not None:
                raise ValueError(f"{path}:{number}: unexpected row after Total")
            if len(fields) == 2 and fields[0] == "Total" and decimal.fullmatch(fields[1]):
                total = int(fields[1])
                continue
            if len(fields) != 3:
                raise ValueError(f"{path}:{number}: malformed section row")
            name, size, address = fields
            if name in sections or not all(decimal.fullmatch(field) for field in (size, address)):
                raise ValueError(f"{path}:{number}: duplicate section or invalid decimal size/address")
            if len(sections) >= 32768:
                raise ValueError(f"{path}:{number}: more than 32768 section rows")
            sections[name] = int(size)
    if total is None:
        raise ValueError(f"{path}: expected a decimal Total row")
    if sum(sections.values()) != total:
        raise ValueError(f"{path}: section sizes do not match the reported total")
    return sections


def sections(args):
    baseline = read_sections(args.baseline)
    candidate = read_sections(args.candidate)
    return {
        "section_delta_bytes": {
            name: candidate.get(name, 0) - baseline.get(name, 0)
            for name in sorted(baseline.keys() | candidate.keys())
        },
        "reported_total_delta_bytes": sum(candidate.values()) - sum(baseline.values()),
    }


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    uart_parser = commands.add_parser("uart", help="evaluate a generic UART baud divisor")
    uart_parser.add_argument("--clock-hz", type=positive, required=True)
    uart_parser.add_argument("--baud", type=positive, required=True)
    uart_parser.add_argument("--oversample", type=bounded_integer(1, 1024), required=True)
    uart_parser.add_argument("--max-divisor", type=positive, required=True)
    uart_parser.add_argument("--divisor-step-denominator", type=bounded_integer(1, 1024), default=1,
                             help="subdivisions per divisor unit, default 1")
    uart_parser.add_argument("--max-error-ppm", type=nonnegative, required=True)
    uart_parser.set_defaults(run=uart)

    timer_parser = commands.add_parser("timer", help="choose edge-aligned prescaler and period")
    timer_parser.add_argument("--clock-hz", type=positive, required=True)
    timer_parser.add_argument("--frequency-hz", type=positive, required=True)
    timer_parser.add_argument("--max-prescaler", type=bounded_integer(0, 65535), required=True)
    timer_parser.add_argument("--max-arr", type=bounded_integer(0, 2**32 - 1), required=True)
    timer_parser.add_argument("--duty-percent", type=nonnegative, help="optional active-high PWM duty")
    timer_parser.set_defaults(run=timer)

    adc_parser = commands.add_parser("adc", help="quantize an ideal unipolar ADC input")
    adc_parser.add_argument("--bits", type=bounded_integer(1, 32), required=True)
    adc_parser.add_argument("--reference-v", type=positive, required=True)
    adc_parser.add_argument("--input-v", type=nonnegative, required=True)
    adc_parser.set_defaults(run=adc)

    bus_parser = commands.add_parser("bus", help="estimate payload throughput for SPI or I2C")
    bus_parser.add_argument("protocol", choices=("spi", "i2c"))
    bus_parser.add_argument("--clock-hz", type=positive, required=True)
    bus_parser.add_argument("--payload-bytes", type=bounded_integer(1, 2**63 - 1), required=True)
    bus_parser.add_argument("--overhead-bytes", type=natural, default=0)
    bus_parser.add_argument("--extra-clocks", type=natural, default=0)
    bus_parser.add_argument("--gap-us", type=nonnegative, default="0")
    bus_parser.set_defaults(run=bus)

    power_parser = commands.add_parser("power", help="calculate cycle charge and optional energy/life")
    power_parser.add_argument("--state", type=state, action="append", required=True,
                              metavar="DURATION_MS,CURRENT_MA", help="repeat for each state in the cycle")
    power_parser.add_argument("--voltage-v", type=positive)
    power_parser.add_argument("--capacity-mah", type=positive, help="usable capacity after derating")
    power_parser.set_defaults(run=power)

    divider_parser = commands.add_parser("divider", help="calculate a loaded or unloaded voltage divider")
    divider_parser.add_argument("--input-v", type=nonnegative, required=True)
    divider_parser.add_argument("--upper-ohm", type=positive, required=True)
    divider_parser.add_argument("--lower-ohm", type=positive, required=True)
    divider_parser.add_argument("--load-ohm", type=positive)
    divider_parser.set_defaults(run=divider)

    buffer_parser = commands.add_parser("buffer", help="bound backlog during a service blackout")
    buffer_parser.add_argument("--burst-bytes", type=natural, required=True)
    buffer_parser.add_argument("--rate-bytes-per-s", type=nonnegative, required=True)
    buffer_parser.add_argument("--blackout-ms", type=nonnegative, required=True)
    buffer_parser.add_argument("--reserved-bytes", type=natural, default=0)
    buffer_parser.set_defaults(run=buffer)

    checksum_parser = commands.add_parser("checksum", help="count binary bytes and compute CRC-32")
    checksum_parser.add_argument("path", type=Path)
    checksum_parser.set_defaults(run=checksum)

    section_parser = commands.add_parser("sections", help="compare two GNU 'size -A -d' captures")
    section_parser.add_argument("baseline", type=Path)
    section_parser.add_argument("candidate", type=Path)
    section_parser.set_defaults(run=sections)
    return parser


def json_fraction(value):
    if value.denominator == 1:
        return value.numerator
    return float(value)


def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        result = args.run(args)
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        print(f"{parser.prog}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, default=json_fraction, allow_nan=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
