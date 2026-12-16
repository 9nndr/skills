#!/usr/bin/env python3
"""
visual_regression.py

Screenshots a local route and compares it against a stored baseline image
for that same route, to catch layout/CSS regressions that a purely
functional check (status codes, DOM presence) would miss entirely.

First run for a given --name saves the baseline. Every run after that
compares against it and reports a pass/fail plus a diff image.

SAFETY: only accepts localhost/127.0.0.1 URLs by default, same guardrail
philosophy as verify_endpoint.js, so this can never be pointed at a real
staging/production URL by accident.

Requires: playwright (from the webapp-testing skill's environment) and
Pillow (pip install Pillow --break-system-packages).

Usage:
  python visual_regression.py --url http://localhost:3000/checkout --name checkout
  python visual_regression.py --url http://localhost:3000/checkout --name checkout --threshold 1.0
"""
import argparse
import os
import sys
from urllib.parse import urlparse

LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "::1"}


def assert_local(url, allow_remote):
    host = urlparse(url).hostname
    if host in LOCAL_HOSTS:
        return
    if allow_remote:
        print(f"⚠️  WARNING: screenshotting non-local host \"{host}\" because --allow-remote was passed.", file=sys.stderr)
        return
    print(
        f"❌ Refusing to screenshot non-local host \"{host}\".\n"
        f"This script only targets localhost/127.0.0.1 by default to avoid accidentally "
        f"capturing a real staging/production page as a \"baseline\" or \"test\".\n"
        f"Re-run with --allow-remote if you are certain this is intentional.",
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--name", required=True, help="Stable identifier for this route (used as the baseline filename)")
    parser.add_argument(
        "--baseline-dir",
        default=".agents/skills/aftercheck/baselines",
        help="Where baseline screenshots are stored (relative to cwd, or absolute)",
    )
    parser.add_argument("--threshold", type=float, default=0.5, help="Max allowed %% of differing pixels before flagging as a regression")
    parser.add_argument("--allow-remote", action="store_true")
    args = parser.parse_args()

    assert_local(args.url, args.allow_remote)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ Playwright (Python) not installed in this environment. This script relies on the same Playwright setup as the webapp-testing skill.", file=sys.stderr)
        sys.exit(2)

    try:
        from PIL import Image, ImageChops
    except ImportError:
        print("❌ Pillow not installed. Run: pip install Pillow --break-system-packages", file=sys.stderr)
        sys.exit(2)

    os.makedirs(args.baseline_dir, exist_ok=True)
    baseline_path = os.path.join(args.baseline_dir, f"{args.name}.png")
    current_path = f"/tmp/visual_current_{args.name}.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(args.url)
        page.wait_for_load_state("networkidle")
        page.screenshot(path=current_path, full_page=True)
        browser.close()

    if not os.path.exists(baseline_path):
        os.replace(current_path, baseline_path)
        print(f"📸 No baseline existed yet for \"{args.name}\" — saved this screenshot as the new baseline:")
        print(f"   {baseline_path}")
        print("Re-run after future changes to compare against it.")
        sys.exit(0)

    base_img = Image.open(baseline_path).convert("RGB")
    curr_img = Image.open(current_path).convert("RGB")

    if base_img.size != curr_img.size:
        print(f"⚠️  Size mismatch — baseline is {base_img.size}, current is {curr_img.size}.")
        print("This usually means a significant layout change (e.g. content height changed a lot). Treat as FAIL and review visually.")
        sys.exit(1)

    diff = ImageChops.difference(base_img, curr_img)
    diff_path = f"/tmp/visual_diff_{args.name}.png"

    bbox = diff.getbbox()
    if bbox is None:
        diff_percent = 0.0
    else:
        diff_pixels = sum(1 for px in diff.getdata() if px != (0, 0, 0))
        total_pixels = base_img.size[0] * base_img.size[1]
        diff_percent = (diff_pixels / total_pixels) * 100
        diff.save(diff_path)

    passed = diff_percent <= args.threshold
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"Visual diff for \"{args.name}\": {diff_percent:.3f}% of pixels differ (threshold {args.threshold}%) — {status}")

    if not passed:
        print(f"Baseline:   {baseline_path}")
        print(f"Current:    {current_path}")
        print(f"Diff image: {diff_path}")
        print("Review the diff image — if the change is intentional (e.g. you meant to redesign this), delete the baseline file to accept the new look as the baseline going forward.")

    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
