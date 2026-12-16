#!/usr/bin/env python3
"""Validate a Pulsar Pattern and draw its amplitude envelope as ASCII.

You cannot feel a pattern from a code review, and a pattern with a bad time
ordering or an out-of-range value fails silently at runtime rather than
throwing. This catches the mechanical mistakes so the only thing left to judge
on a real device is whether it feels right.

Usage:
  check_pattern.py pattern.json
  check_pattern.py --stdin < pattern.json
  cat MyPattern.ts | check_pattern.py --stdin   # JS object literals are tolerated

Exit code 1 if there are errors, 0 if only warnings.
"""
import argparse
import json
import re
import sys

ANDROID_GRID_MS = 50  # Android timing precision is ~50ms vs ~5ms on iOS


def coerce_json(text):
    """Accept a JS/TS object literal as well as strict JSON."""
    text = text.strip()
    # pull the pattern out of `const x: Pattern = {...};` style source
    if not text.startswith("{"):
        start = text.find("{")
        if start == -1:
            raise ValueError("no object found in input")
        depth, end = 0, None
        for i, ch in enumerate(text[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        text = text[start:end]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    stripped = re.sub(r"//[^\n]*", "", text)
    stripped = re.sub(r"/\*.*?\*/", "", stripped, flags=re.S)
    stripped = re.sub(r"([{,]\s*)([A-Za-z_$][\w$]*)\s*:", r'\1"\2":', stripped)
    stripped = re.sub(r",(\s*[}\]])", r"\1", stripped)
    stripped = stripped.replace("'", '"')
    return json.loads(stripped)


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.notes = []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warnings.append(m)

    def note(self, m):
        self.notes.append(m)


def check_points(pts, label, r, value_key):
    last_t = None
    for i, pt in enumerate(pts):
        where = f"{label}[{i}]"
        if not isinstance(pt, dict):
            r.err(f"{where} is not an object")
            continue
        if "time" not in pt:
            r.err(f"{where} has no `time`")
            continue
        t = pt["time"]
        if not isinstance(t, (int, float)):
            r.err(f"{where}.time must be a number (milliseconds from pattern start)")
            continue
        if t < 0:
            r.err(f"{where}.time is negative ({t})")
        if last_t is not None and t < last_t:
            r.err(f"{where}.time goes backwards ({t} after {last_t}) — points must be in ascending time order")
        last_t = t
        for k in value_key:
            if k not in pt:
                r.err(f"{where} has no `{k}`")
                continue
            v = pt[k]
            if not isinstance(v, (int, float)):
                r.err(f"{where}.{k} must be a number")
            elif not (0 <= v <= 1):
                r.err(f"{where}.{k} is {v} — must be normalized 0-1, not a percentage or Hz")


def envelope_ascii(pts, width=64, height=9):
    if len(pts) < 2:
        return None
    t_max = max(p["time"] for p in pts) or 1
    rows = [[" "] * width for _ in range(height)]
    prev = None
    for x in range(width):
        t = t_max * x / (width - 1)
        # linear interpolation between control points
        v = pts[-1]["value"]
        for a, b in zip(pts, pts[1:]):
            if a["time"] <= t <= b["time"]:
                span = b["time"] - a["time"]
                f = 0 if span == 0 else (t - a["time"]) / span
                v = a["value"] + (b["value"] - a["value"]) * f
                break
        y = height - 1 - int(round(max(0.0, min(1.0, v)) * (height - 1)))
        rows[y][x] = "*"
        if prev is not None and abs(y - prev) > 1:
            for yy in range(min(y, prev) + 1, max(y, prev)):
                rows[yy][x] = "|"
        prev = y
    out = []
    for i, row in enumerate(rows):
        tick = "1.0" if i == 0 else ("0.0" if i == height - 1 else "   ")
        out.append(f"  {tick} |" + "".join(row))
    out.append("       +" + "-" * width)
    out.append(f"        0ms{' ' * (width - 12)}{int(t_max)}ms")
    return "\n".join(out)


def analyse(pat, r):
    if not isinstance(pat, dict):
        r.err("pattern must be an object")
        return
    for key in ("discretePattern", "continuousPattern"):
        if key not in pat:
            r.err(f"missing `{key}` — the Pattern type requires both fields. "
                  f"Use an empty array / empty arrays if you don't need it.")
    disc = pat.get("discretePattern", [])
    cont = pat.get("continuousPattern", {}) or {}
    amp = cont.get("amplitude", []) if isinstance(cont, dict) else []
    frq = cont.get("frequency", []) if isinstance(cont, dict) else []

    if isinstance(cont, dict):
        for k in ("amplitude", "frequency"):
            if k not in cont:
                r.err(f"continuousPattern is missing `{k}` (use [] to opt out)")
    if not isinstance(disc, list):
        r.err("discretePattern must be an array")
        disc = []

    check_points(disc, "discretePattern", r, ("amplitude", "frequency"))
    check_points(amp, "continuousPattern.amplitude", r, ("value",))
    check_points(frq, "continuousPattern.frequency", r, ("value",))

    if not disc and not amp:
        r.err("pattern is empty — nothing will play")
        return

    # --- timing realism -------------------------------------------------
    gaps = [(disc[i]["time"] - disc[i - 1]["time"], i) for i in range(1, len(disc))
            if isinstance(disc[i].get("time"), (int, float))
            and isinstance(disc[i - 1].get("time"), (int, float))]
    tight = [(g, i) for g, i in gaps if 0 < g < ANDROID_GRID_MS]
    if tight:
        detail = ", ".join(f"{g:g}ms before event {i}" for g, i in tight[:4])
        r.warn(f"{len(tight)} discrete gap(s) under {ANDROID_GRID_MS}ms ({detail}). "
               f"Android's timing precision is ~50ms, so these pulses may smear into one. "
               f"Fine if the tight cluster is a texture; a problem if the user is meant to count the beats.")
    zero_gaps = [i for g, i in gaps if g == 0]
    if zero_gaps:
        r.warn(f"discrete events share the same timestamp (event {zero_gaps[0]}) — "
               f"they will stack into one stronger hit rather than read as two.")

    # --- envelope hygiene, matching the shipped preset convention -------
    if amp:
        if amp[0]["time"] != 0:
            r.warn(f"amplitude envelope starts at {amp[0]['time']}ms, not 0 — "
                   f"prepend {{ time: 0, value: 0 }} so the ramp-in is explicit.")
        elif amp[0].get("value", 0) != 0:
            r.warn(f"amplitude envelope starts at value {amp[0]['value']} instead of 0. "
                   f"All 101 shipped Pulsar presets open at 0 and rise over the first ~5-8ms; "
                   f"an instant-on envelope can click or be clamped.")
        if amp[-1].get("value", 0) != 0:
            r.warn(f"amplitude envelope ends at value {amp[-1]['value']} instead of 0. "
                   f"Every shipped preset returns to 0 — otherwise the haptic is cut off "
                   f"mid-vibration instead of released.")
        if len(amp) >= 2 and amp[0].get("value") == 0:
            attack = amp[1]["time"] - amp[0]["time"]
            if attack > 60:
                r.note(f"slow attack ({attack:g}ms to first peak) — reads as a swell/fade-in, "
                       f"not a tap. Intentional for ramps, wrong for button feedback.")

    # --- duration budget ------------------------------------------------
    total = 0
    for seq in (disc, amp, frq):
        for pt in seq:
            if isinstance(pt.get("time"), (int, float)):
                total = max(total, pt["time"])
    if total > 2500:
        r.warn(f"total duration {total:g}ms. The longest shipped preset is 3200ms, but anything "
               f"over ~1s should be a deliberate celebration or ambient effect — not feedback "
               f"on a tap. Users will be into their next action before it finishes.")
    elif total == 0:
        r.note("single-instant pattern (one event at t=0) — this is a legitimate impulse.")
    if len(disc) > 15:
        r.warn(f"{len(disc)} discrete events; the busiest shipped preset uses 15. "
               f"Past that the individual beats stop being distinguishable by touch.")

    # --- the frequency trap ---------------------------------------------
    amp_vals = [p.get("value") for p in amp if isinstance(p.get("value"), (int, float))]
    frq_vals = [p.get("value") for p in frq if isinstance(p.get("value"), (int, float))]
    disc_amps = [p.get("amplitude") for p in disc if isinstance(p.get("amplitude"), (int, float))]
    amp_range = (max(amp_vals) - min(amp_vals)) if amp_vals else 0
    disc_range = (max(disc_amps) - min(disc_amps)) if disc_amps else 0
    frq_range = (max(frq_vals) - min(frq_vals)) if frq_vals else 0
    if frq_range > 0.25 and amp_range < 0.15 and disc_range < 0.15:
        r.warn("the pattern's expression lives almost entirely in `frequency` while amplitude "
               "stays flat. Frequency is only truly honoured on iOS and Android API 36+ "
               "(ADVANCED_SUPPORT); most Android devices will render this as one featureless "
               "buzz. Carry the meaning in amplitude and timing, and let frequency add colour.")

    if amp and not disc:
        r.note("continuous-only pattern. Only 7 of 151 shipped presets do this — the house style "
               "is to also place discrete events on the onsets so the attack survives on devices "
               "that can't render a smooth envelope.")
    if disc and not amp:
        r.note("discrete-only pattern (45 of 151 shipped presets do this). Good for clicks and "
               "rhythmic sequences; add a continuous envelope only if you want sustained body.")

    total_pts = len(disc) + len(amp) + len(frq)
    r.note(f"{len(disc)} discrete event(s), {len(amp)} amplitude point(s), "
           f"{len(frq)} frequency point(s), {total:g}ms total.")
    return amp, total_pts


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?", help="JSON (or JS object literal) containing the Pattern")
    p.add_argument("--stdin", action="store_true", help="read from stdin")
    args = p.parse_args()

    if args.stdin or not args.file:
        text = sys.stdin.read()
    else:
        with open(args.file) as f:
            text = f.read()

    try:
        pat = coerce_json(text)
    except Exception as e:
        print(f"Could not parse input as a Pattern: {e}", file=sys.stderr)
        sys.exit(1)

    # tolerate a wrapper like { myPattern: {...} }
    if (isinstance(pat, dict) and "discretePattern" not in pat
            and "continuousPattern" not in pat and len(pat) == 1):
        pat = next(iter(pat.values()))

    r = Report()
    result = analyse(pat, r)

    amp = result[0] if result else []
    art = envelope_ascii(amp) if amp else None
    if art:
        print("Amplitude envelope:")
        print(art)
        print()

    for m in r.errors:
        print(f"ERROR   {m}")
    for m in r.warnings:
        print(f"WARN    {m}")
    for m in r.notes:
        print(f"note    {m}")

    if not r.errors and not r.warnings:
        print("OK — pattern is structurally valid and within normal design bounds.")
    print("\nStructure is all this can check. Whether it feels right is a device question: "
          "run it on a real iPhone and a real mid-range Android before shipping.")
    sys.exit(1 if r.errors else 0)


if __name__ == "__main__":
    main()
