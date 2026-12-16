#!/usr/bin/env python3
"""The version lives in four places. They must agree.

  .claude-plugin/plugin.json        version
  .claude-plugin/marketplace.json   metadata.version
  .claude-plugin/marketplace.json   plugins[0].version
  CHANGELOG.md                      the newest released ## [x.y.z] heading

tools/release.sh bumps all of them together; this is the check that it did.
Run with a tag name to also assert the tag matches:  check_version.py v0.2.0
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")

plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
changelog = (ROOT / "CHANGELOG.md").read_text()

found = {
    "plugin.json → version": plugin.get("version"),
    "marketplace.json → metadata.version": market.get("metadata", {}).get("version"),
    "marketplace.json → plugins[0].version": (market.get("plugins") or [{}])[0].get("version"),
}

released = re.findall(r"^## \[(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\]", changelog, re.M)
found["CHANGELOG.md → newest release heading"] = released[0] if released else None

errors = []

for where, value in found.items():
    if value is None:
        errors.append(f"missing version: {where}")
    elif not SEMVER.match(value):
        errors.append(f"not semver: {where} = {value!r}")

values = {v for v in found.values() if v}
if len(values) > 1:
    errors.append("versions disagree:\n" + "\n".join(f"    {w:<42} {v}" for w, v in found.items()))

if "## [Unreleased]" not in changelog:
    errors.append("CHANGELOG.md has no '## [Unreleased]' section")

# Optional: assert a release tag matches what the manifests claim.
tag = sys.argv[1] if len(sys.argv) > 1 else None
if tag:
    want = tag[1:] if tag.startswith("v") else tag
    if want not in values:
        errors.append(f"tag {tag} does not match the declared version {sorted(values)}")

if errors:
    for e in errors:
        print(f"::error::{e}")
    sys.exit(1)

print(f"ok   version {values.pop()} consistent across all four locations")
