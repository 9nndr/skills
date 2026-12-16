#!/usr/bin/env python3
"""Relative links in site/ must resolve, and no authoring-time URLs may survive.

The site pages were hand-written, so there is no build step to catch a link that points
at a file that isn't there, or at a claude.ai artifact preview.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = ROOT / "site"

HREF = re.compile(r'href="([^"]+)"')
FORBIDDEN = re.compile(r"claude\.ai/code/artifact|claude\.ai/public/artifacts|localhost:\d+/artifact")

errors = []
pages = sorted(SITE.glob("*.html"))

if not pages:
    print("::error::no HTML pages found in site/")
    sys.exit(1)

for page in pages:
    text = page.read_text()
    ids = set(re.findall(r'id="([^"]+)"', text))

    for hit in FORBIDDEN.findall(text):
        errors.append(f"{page.name}: leftover authoring URL — {hit}")

    for href in HREF.findall(text):
        if href.startswith(("http://", "https://", "mailto:", "data:", "#")):
            if href.startswith("#") and len(href) > 1 and href[1:] not in ids:
                errors.append(f"{page.name}: anchor {href} has no matching id")
            continue

        target, _, frag = href.partition("#")
        if not target:
            continue
        dest = (SITE / target).resolve()
        if not dest.exists():
            errors.append(f"{page.name}: relative link {href} → missing file {target}")
        elif frag and dest.suffix == ".html":
            if frag not in set(re.findall(r'id="([^"]+)"', dest.read_text())):
                errors.append(f"{page.name}: {href} — no id {frag!r} in {target}")

if errors:
    for e in errors:
        print(f"::error::{e}")
    sys.exit(1)

print(f"ok   {len(pages)} pages, all relative links and anchors resolve")
