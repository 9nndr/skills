#!/usr/bin/env python3
"""Print one version's section from CHANGELOG.md — the body of the GitHub Release.

    changelog_section.py 0.2.0
    changelog_section.py v0.2.0
"""
import pathlib
import re
import sys

if len(sys.argv) != 2:
    print("usage: changelog_section.py <version>", file=sys.stderr)
    sys.exit(64)

version = sys.argv[1].lstrip("v")
root = pathlib.Path(__file__).resolve().parents[2]
text = (root / "CHANGELOG.md").read_text()

match = re.search(
    rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)",
    text,
    re.M | re.S,
)

if not match or not match.group(1).strip():
    print(f"::error::CHANGELOG.md has no entry for {version}", file=sys.stderr)
    sys.exit(1)

body = match.group(1).strip()
# Drop the link-reference block if it trailed into the capture.
body = re.sub(r"\n\[[^\]]+\]:\s*http\S+", "", body).strip()

print(body)
print()
print(f"**Full changelog:** https://github.com/KarimEbrahemAbdelaziz/FlutterYard/blob/v{version}/CHANGELOG.md")
