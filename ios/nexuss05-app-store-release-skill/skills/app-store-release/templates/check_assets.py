#!/usr/bin/env python3
"""Check App Store images before upload.

For every .png/.jpg/.jpeg in the given files or folders (recursively) it checks:
  - the pixel size is one App Store Connect accepts, and which slot it fits;
  - there is no alpha channel (transparent images are refused);
  - the colour mode is RGB (no CMYK, greyscale or palette);
  - the 5244x2950 universal creative asset is a PNG.

Usage:  python3 check_assets.py <file-or-folder> [...]
Needs:  Pillow  (pip install pillow)
Exit status is 1 if any file fails. Sizes reflect Apple's specs as of 2026;
update ACCEPTED when Apple changes them.
"""
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: pip install pillow")

# (width, height) -> slot. Portrait and landscape are both accepted for screenshots.
_SCREENSHOTS = {
    "iPhone 6.9\"": [(1320, 2868), (1290, 2796), (1260, 2736)],
    "iPhone 6.5\"": [(1284, 2778), (1242, 2688)],
    "iPhone 6.3\"": [(1206, 2622), (1179, 2556)],
    "iPhone 6.1\"": [(1170, 2532), (1125, 2436), (1080, 2340)],
    "iPhone 5.5\"": [(1242, 2208)],
    "iPhone 4.7\"": [(750, 1334)],
    "Foldable iPhone outer": [(1398, 2034)],
    "Foldable iPhone inner": [(2007, 2853)],
    "iPad 13\"": [(2064, 2752), (2048, 2732)],
    "Mac (16:10)": [(1280, 800), (1440, 900), (2560, 1600), (2880, 1800)],
    "Apple TV": [(1920, 1080), (3840, 2160)],
    "Vision Pro": [(3840, 2160)],
    "Apple Watch Ultra 3": [(422, 514)],
    "Apple Watch Ultra/Ultra 2": [(410, 502)],
    "Apple Watch 46 mm": [(416, 496)],
    "Apple Watch 45 mm": [(396, 484)],
    "Apple Watch 44 mm": [(368, 448)],
    "Apple Watch 42 mm (Series 3)": [(312, 390)],
}
ACCEPTED: dict[tuple[int, int], set[str]] = {}
for slot, sizes in _SCREENSHOTS.items():
    for w, h in sizes:
        ACCEPTED.setdefault((w, h), set()).add(slot)
        if "Watch" not in slot and not slot.startswith(("Mac", "Apple TV", "Vision")):
            ACCEPTED.setdefault((h, w), set()).add(slot + " (landscape)")
ACCEPTED.setdefault((5244, 2950), set()).add("Universal creative asset (PNG only)")
ACCEPTED.setdefault((3840, 1646), set()).add("Product page header 21:9")
ACCEPTED.setdefault((1024, 1024), set()).add("App icon")


def search_results_slot(w: int, h: int) -> str | None:
    """Search-results art is any 3:2 size from 1920x1280 to 3840x2560."""
    if 1920 <= w <= 3840 and 1280 <= h <= 2560 and w * 2 == h * 3:
        return "Search results 3:2"
    return None


def in_app_event_slot(w: int, h: int) -> str | None:
    if 1920 <= w <= 3840 and w * 9 == h * 16:
        return "In-App Event card 16:9"
    if 1080 <= w <= 2160 and w * 16 == h * 9:
        return "In-App Event details 9:16"
    return None


def check(path: Path) -> list[str]:
    problems = []
    try:
        with Image.open(path) as im:
            w, h = im.size
            fmt = (im.format or "").upper()
            mode = im.mode
            has_alpha = mode in ("RGBA", "LA", "PA") or (mode == "P" and "transparency" in im.info)
    except Exception as e:  # unreadable or not an image
        return [f"cannot open: {e}"]

    slots = set(ACCEPTED.get((w, h), set()))
    for extra in (search_results_slot(w, h), in_app_event_slot(w, h)):
        if extra:
            slots.add(extra)
    if not slots:
        problems.append(f"{w}x{h} is not an accepted App Store size")
    if has_alpha:
        problems.append(f"has an alpha channel ({mode}); flatten to RGB")
    elif mode != "RGB":
        problems.append(f"colour mode {mode}; save as RGB")
    if fmt not in ("PNG", "JPEG"):
        problems.append(f"format {fmt or 'unknown'}; use PNG or JPEG")
    if (w, h) == (5244, 2950) and fmt != "PNG":
        problems.append("the 5244x2950 universal asset must be PNG")
    return problems if problems else [f"OK  {w}x{h}  {', '.join(sorted(slots))}"]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    files = []
    for arg in argv:
        p = Path(arg)
        if p.is_dir():
            files += sorted(q for q in p.rglob("*") if q.suffix.lower() in (".png", ".jpg", ".jpeg"))
        elif p.is_file():
            files.append(p)
        else:
            print(f"skip: {arg} not found")
    failed = 0
    for f in files:
        result = check(f)
        ok = len(result) == 1 and result[0].startswith("OK")
        failed += 0 if ok else 1
        print(("PASS " if ok else "FAIL ") + str(f))
        for line in result:
            if not ok:
                print("     - " + line)
            else:
                print("     " + line)
    print(f"\n{len(files) - failed}/{len(files)} files passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
