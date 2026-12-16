#!/usr/bin/env python3
"""Track a Google Play closed test against the new personal account rule.

New personal developer accounts must run a closed test with at least N testers (default 12)
who have stayed opted in for at least D continuous days (default 14) before applying for
production access. This script reads a tester CSV and reports who counts, who does not yet,
and the earliest date the requirement can be met.

CSV columns (header names are matched loosely):
  email                      required
  opted_in / joined / date   date the tester opted in (YYYY-MM-DD or DD/MM/YYYY)
  opted_out / left           optional date the tester left the test

Exit codes: 0 = requirement met on --today, 1 = not met yet, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d", "%d %b %Y", "%d %B %Y")
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

ALIASES = {
    "email": ("email", "e-mail", "tester", "tester email", "gmail", "account"),
    "joined": ("opted_in", "opted in", "optin", "joined", "join date", "date", "start", "added"),
    "left": ("opted_out", "opted out", "left", "removed", "end"),
}


def parse_date(value: str) -> dt.date | None:
    value = (value or "").strip().translate(BN_DIGITS)
    if not value:
        return None
    value = value.split("T")[0].split(" ")[0] if re.match(r"^\d{4}-\d{2}-\d{2}[T ]", value) else value
    for fmt in DATE_FORMATS:
        try:
            return dt.datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised date {value!r}")


def map_columns(header: list[str]) -> dict[str, str]:
    norm = {h: h.strip().lower().replace("_", " ") for h in header}
    found: dict[str, str] = {}
    for key, names in ALIASES.items():
        for h, n in norm.items():
            if h in found.values():
                continue
            if n in {a.replace("_", " ") for a in names}:
                found[key] = h
                break
    if "email" not in found:
        raise ValueError("CSV needs an email column")
    if "joined" not in found:
        raise ValueError("CSV needs an opted-in date column (opted_in, joined or date)")
    return found


def analyse(rows: list[dict], today: dt.date, required: int = 12, days: int = 14) -> dict:
    testers, problems, seen = [], [], set()
    for i, row in enumerate(rows, start=2):
        email = (row.get("email") or "").strip().lower()
        if not email:
            continue
        if not EMAIL_RE.match(email):
            problems.append(f"line {i}: invalid email {email!r}")
            continue
        if email in seen:
            problems.append(f"line {i}: duplicate tester {email}")
            continue
        seen.add(email)
        try:
            joined = parse_date(row.get("joined", ""))
            left = parse_date(row.get("left", ""))
        except ValueError as exc:
            problems.append(f"line {i}: {exc}")
            continue
        if joined is None:
            problems.append(f"line {i}: {email} has no opt-in date (not opted in yet?)")
            continue
        qualifies_on = joined + dt.timedelta(days=days)
        active = left is None or left > today
        if not active:
            status = "left"
        elif joined > today:
            status = "future"
        elif qualifies_on <= today:
            status = "qualified"
        else:
            status = "counting"
        testers.append(
            {
                "email": email,
                "opted_in": joined.isoformat(),
                "opted_out": left.isoformat() if left else None,
                "days_opted_in": max(0, ((left if not active else today) - joined).days),
                "qualifies_on": qualifies_on.isoformat(),
                "status": status,
            }
        )
    active = [t for t in testers if t["status"] in ("qualified", "counting", "future")]
    qualified = [t for t in testers if t["status"] == "qualified"]
    dates = sorted(dt.date.fromisoformat(t["qualifies_on"]) for t in active)
    if len(dates) >= required:
        earliest = max(dates[required - 1], today) if len(qualified) < required else today
        need_more = 0
    else:
        need_more = required - len(dates)
        earliest = max([today + dt.timedelta(days=days)] + dates)
    met = len(qualified) >= required
    return {
        "today": today.isoformat(),
        "required_testers": required,
        "required_days": days,
        "active_testers": len(active),
        "qualified_testers": len(qualified),
        "requirement_met": met,
        "testers_still_needed": need_more,
        "earliest_apply_date": earliest.isoformat(),
        "buffer_advice": (
            "fine"
            if len(active) >= required + 3
            else f"add {required + 3 - len(active)} more tester(s) as a buffer; testers who opt out stop counting"
        ),
        "testers": sorted(testers, key=lambda t: (t["qualifies_on"], t["email"])),
        "problems": problems,
    }


def read_csv(path: str) -> list[dict]:
    if path == "-":
        text = sys.stdin.read()
    else:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            text = fh.read()
    reader = csv.DictReader(io.StringIO(text))
    cols = map_columns(reader.fieldnames or [])
    return [{k: (r.get(v) or "") for k, v in cols.items()} for r in reader]


def render(r: dict) -> str:
    lines = [
        f"Closed test status on {r['today']}: {r['qualified_testers']}/{r['required_testers']} testers have "
        f"{r['required_days']}+ continuous days ({r['active_testers']} active)",
        "Requirement MET - you can apply for production access."
        if r["requirement_met"]
        else f"Not met yet. Earliest apply date: {r['earliest_apply_date']}"
        + (f" (needs {r['testers_still_needed']} more tester(s) opted in today)" if r["testers_still_needed"] else ""),
        f"Buffer: {r['buffer_advice']}",
        "",
        "| Tester | Opted in | Days | Qualifies on | Status |",
        "| --- | --- | --- | --- | --- |",
    ]
    for t in r["testers"]:
        lines.append(f"| {t['email']} | {t['opted_in']} | {t['days_opted_in']} | {t['qualifies_on']} | {t['status']} |")
    if r["problems"]:
        lines += ["", "Problems:"] + [f"- {p}" for p in r["problems"]]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv", help="tester CSV, or - for stdin")
    p.add_argument("--today", help="date to evaluate (YYYY-MM-DD), default today")
    p.add_argument("--testers", type=int, default=12, help="testers required (default 12)")
    p.add_argument("--days", type=int, default=14, help="continuous opted-in days required (default 14)")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        today = parse_date(args.today) if args.today else dt.date.today()
        rows = read_csv(args.csv)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = analyse(rows, today, args.testers, args.days)
    print(json.dumps(result, indent=2) if args.json else render(result))
    return 0 if result["requirement_met"] else 1


if __name__ == "__main__":
    sys.exit(main())
