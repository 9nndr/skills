#!/usr/bin/env python3
"""Search the Pulsar preset library (151 core + 46 system presets).

Examples:
  find_preset.py "payment success"          # keyword search over name + description + tags
                                            # (all-keyword matches rank first, then any-keyword)
  find_preset.py --intensity Bold --duration Short
  find_preset.py "error" --intensity Bold --sharpness Rigid
  find_preset.py --show Fanfare             # full record + pattern JSON for one preset
  find_preset.py --axes                     # print the tag taxonomy
  find_preset.py --system                   # list OS-native system presets instead

Axis values (case-insensitive):
  --intensity  Gentle | Substantial | Bold          (how strong)
  --sharpness  Soft | Flexible | Rigid              (how crisp)
  --shape      Peak | Impulses | Solid | Bumps | Saw | Pattern | Ramp
  --duration   Impulse | Short | Extended | Long    (<100ms | 100-250 | 250-600 | 600+)
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "assets", "presets.json")

AXES = {
    "intensity": ["Gentle", "Substantial", "Bold"],
    "sharpness": ["Soft", "Flexible", "Rigid"],
    "shape": ["Peak", "Impulses", "Solid", "Bumps", "Saw", "Pattern", "Ramp"],
    "duration": ["Impulse", "Short", "Extended", "Long"],
}

AXIS_HELP = """Tag taxonomy — every core preset carries one tag per axis.

INTENSITY (amplitude: how strong it feels)
  Gentle       low amplitude, stays in the background. Subtle confirmations, hover,
               passive nudges, accessibility hints.
  Substantial  medium amplitude, clear but not disruptive. The default for ordinary UI:
               button taps, toggles, form confirmations, menu selection.
  Bold         high amplitude, commands attention. Reserve for critical alerts, errors,
               destructive confirmations, game impacts, payment failure.

SHARPNESS (frequency: how crisp it feels)
  Soft         low frequency, rounded and cushioned. Calm, ambient, wellness.
  Flexible     medium frequency, neutral. General-purpose UI and notifications.
  Rigid        high frequency, crisp and mechanical. Keyboards, pickers, dial clicks,
               anything that should feel precise.

SHAPE (the amplitude envelope)
  Peak      one rise and fall — single-event feedback (button press, shutter, like).
  Impulses  discrete pulses separated by silence — clicks, ticks, Morse-like sequences.
  Solid     sustained constant amplitude — ongoing process, recording, hold-to-confirm.
  Bumps     multiple peaks — multi-step feedback, rhythmic notification, reward.
  Saw       sharp rise then abrupt drop (or the reverse) — ratchet, reel spin, snap.
  Pattern   structured repeating rhythm — branded signature, custom ringtone, footsteps.
  Ramp      linear build or decay — sliders, swipe-to-dismiss, countdown, pull tension.

DURATION
  Impulse   < 100 ms   keyboard taps, instant confirmations
  Short     100-250 ms button presses, toggles, tab switches
  Extended  250-600 ms notifications, payment success, form submission
  Long      600 ms +   celebrations, level-up, game effects, elaborate alerts
"""


def load():
    with open(DATA) as f:
        return json.load(f)


def matches(rec, args, terms):
    if args.system:
        if rec["set"] == "core":
            return False
    else:
        if rec["set"] != "core":
            return False
    if not rec.get("rnAvailable", True):
        return False
    for axis in AXES:
        want = getattr(args, axis)
        if want and want.lower() not in [t.lower() for t in rec["axes"].get(axis, [])]:
            return False
    if args.max_ms is not None and (rec["durationMs"] or 0) > args.max_ms:
        return False
    if args.min_ms is not None and (rec["durationMs"] or 0) < args.min_ms:
        return False
    if terms:
        # at least one term must appear (substring, so "pay" hits "payment");
        # score() ranks records matching *all* terms above partial matches
        return term_hits(rec, terms) > 0
    return True


def haystack(rec):
    return (rec["name"] + " " + rec["description"] + " " + " ".join(rec["tags"])).lower()


def term_hits(rec, terms):
    hay = haystack(rec)
    return sum(1 for t in terms if t in hay)


def score(rec, terms):
    """Rank by how many terms matched, then name hits above description hits
    (so `find_preset.py snap` surfaces Snap first)."""
    if not terms:
        return (0, rec["name"])
    name = rec["name"].lower()
    s = -1000 * term_hits(rec, terms)
    for t in terms:
        if name == t:
            s -= 100
        elif t in name:
            s -= 40
        if t in rec["description"].lower():
            s -= 10
    return (s, rec["name"])


def fmt_row(rec):
    dur = rec["durationMs"]
    dur = f"{dur}ms" if dur is not None else "-"
    axis_tags = "/".join(rec["tags"])
    return f"  {rec['call']+'()':<42} {dur:>7}  {axis_tags}\n      {rec['description']}"


def main():
    p = argparse.ArgumentParser(
        description="Search the Pulsar haptic preset library.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("query", nargs="*", help="keyword(s) to match against name + description")
    for axis, vals in AXES.items():
        p.add_argument(f"--{axis}", choices=vals + [v.lower() for v in vals], metavar=f"{{{','.join(vals)}}}")
    p.add_argument("--max-ms", type=int, help="only presets no longer than this")
    p.add_argument("--min-ms", type=int, help="only presets at least this long")
    p.add_argument("--system", action="store_true", help="search OS-native system presets instead of the core library")
    p.add_argument("--show", metavar="NAME", help="print the full record + pattern JSON for one preset")
    p.add_argument("--axes", action="store_true", help="print the tag taxonomy and exit")
    p.add_argument("-n", "--limit", type=int, default=12, help="max results (default 12)")
    args = p.parse_args()

    if args.axes:
        print(AXIS_HELP)
        return

    data = load()

    if args.show:
        want = args.show.lower().replace(" ", "")
        hit = next((r for r in data if r["name"].lower() == want
                    or (r["call"] or "").split(".")[-1].lower() == want), None)
        if not hit:
            import difflib
            names = [r["name"] for r in data if r.get("rnAvailable", True)]
            close = difflib.get_close_matches(args.show, names, n=3, cutoff=0.6)
            hint = f" Did you mean: {', '.join(close)}?" if close else ""
            print(f"No preset named {args.show!r}.{hint} Try: find_preset.py {args.show}", file=sys.stderr)
            sys.exit(1)
        print(f"{hit['name']}  —  {hit['durationMs']}ms  —  {'/'.join(hit['tags'])}")
        print(f"{hit['description']}\n")
        print(f"import {{ Presets }} from 'react-native-pulsar';\n\n{hit['call']}();\n")
        print("Pattern definition (copy this as a starting point for a custom pattern):")
        print(json.dumps(hit["pattern"], indent=2))
        return

    terms = [t.lower() for t in re.split(r"\s+", " ".join(args.query)) if t]
    hits = [r for r in data if matches(r, args, terms)]
    hits.sort(key=lambda r: score(r, terms))

    if not hits:
        print("No presets matched. Loosen the filters, or try fewer keywords —")
        print("descriptions are short, so 'checkout' may miss where 'payment' hits.")
        return

    label = "system" if args.system else "core"
    if len(terms) > 1:
        full = sum(1 for r in hits if term_hits(r, terms) == len(terms))
        if full == 0:
            print(f"No preset matches all of: {', '.join(terms)}. Showing presets matching any of them,\n"
                  f"best matches first — descriptions are short, so try the single most specific word.\n")
        elif full < len(hits):
            print(f"{full} preset(s) match every keyword (listed first); {len(hits) - full} match some.\n")
    print(f"{len(hits)} {label} preset(s) matched; showing {min(len(hits), args.limit)}:\n")
    for rec in hits[: args.limit]:
        print(fmt_row(rec))
        print()
    if len(hits) > args.limit:
        print(f"...{len(hits) - args.limit} more. Narrow with --intensity / --duration, or -n {len(hits)}.")


if __name__ == "__main__":
    main()
