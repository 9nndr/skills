#!/usr/bin/env python3
"""Every hook script must be wired into BOTH harnesses, and every wired path must exist.

A hook present in hooks/hooks.json but absent from cursor/hooks.template.json is the
single easiest way to silently break Cursor parity, and reviewers miss it. This catches it.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

on_disk = {p.name for p in (ROOT / "hooks").glob("*.sh")} - {"_lib.sh"}

claude_raw = (ROOT / "hooks/hooks.json").read_text()
cursor_raw = (ROOT / "cursor/hooks.template.json").read_text()

json.loads(claude_raw)   # parse guard; CI checks JSON validity separately too
json.loads(cursor_raw)

script = re.compile(r"([A-Za-z0-9_-]+\.sh)")
in_claude = set(script.findall(claude_raw)) - {"_lib.sh"}
in_cursor = set(script.findall(cursor_raw)) - {"_lib.sh"}

errors = []

for name in sorted(on_disk - in_claude):
    errors.append(f"{name} exists in hooks/ but is not wired in hooks/hooks.json")
for name in sorted(on_disk - in_cursor):
    errors.append(f"{name} exists in hooks/ but is not wired in cursor/hooks.template.json")
for name in sorted(in_claude - on_disk):
    errors.append(f"hooks/hooks.json references {name}, which does not exist")
for name in sorted(in_cursor - on_disk):
    errors.append(f"cursor/hooks.template.json references {name}, which does not exist")
for name in sorted(in_claude ^ in_cursor):
    errors.append(f"{name} is wired in only one harness — parity broken")

if errors:
    for e in errors:
        print(f"::error::{e}")
    sys.exit(1)

print(f"ok   {len(on_disk)} hooks wired in both harnesses")
