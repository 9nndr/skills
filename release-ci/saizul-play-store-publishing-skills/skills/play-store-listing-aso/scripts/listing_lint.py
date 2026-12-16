#!/usr/bin/env python3
"""Lint a Google Play store listing (title, short and full description) before you submit it.

Checks length limits (30 / 80 / 4000 characters), promotional or ranking words in the title and
short description (English and Bangla), emoji and repeated symbols, ALL CAPS words, testimonial
and star-rating claims, keyword stuffing in the full description, leftover placeholders, and
(with --keywords) which target keywords appear where.

Input: a JSON file {"title", "short_description", "full_description"} or a Markdown/text file
with sections headed "Title", "Short description" and "Full description".

Exit codes: 0 = no errors or warnings, 1 = findings, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

LIMITS = {"title": 30, "short_description": 80, "full_description": 4000}
PROMO_TERMS = [
    r"best",
    r"#\s?1",
    r"no\.?\s?1",
    r"number one",
    r"top",
    r"top[- ]rated",
    r"free",
    r"sale",
    r"discount",
    r"\d+\s?% off",
    r"cheapest",
    r"new",
    r"hot",
    r"download now",
    r"install now",
    r"award[- ]winning",
    r"app of the year",
    r"million downloads",
    r"editor'?s choice",
    "সেরা",
    "এক নম্বর",
    "নম্বর ১",
    "ফ্রি",
    "বিনামূল্যে",
    "ছাড়",
    "অফার",
]
PROMO_RE = re.compile(r"(?<![\w])(" + "|".join(PROMO_TERMS) + r")(?![\w])", re.I)
EMOJI_RE = re.compile("[\U0001f300-\U0001faff\U00002600-\U000027bf\U0001f000-\U0001f2ff\U0001f900-\U0001f9ff⭐⬆✅❌]")
REPEAT_SYMBOL_RE = re.compile(r"([!?*~#$+=_|><.-])\1{2,}")
CAPS_RE = re.compile(r"\b[A-Z][A-Z0-9]{3,}\b")
PLACEHOLDER_RE = re.compile(r"\{[^}]*\}|\[[A-Z][A-Z _-]+\]|\bTODO\b|\bTBD\b|lorem ipsum", re.I)
TESTIMONIAL_RE = re.compile(
    r"(★{3,}|\b[45](\.\d)?\s?stars?\b|\brated\s+[45]|\"[^\"]{10,}\"\s*[-–—]\s*\w+|\buser reviews?\b|"
    r"\b(million|lakh|crore)s?\s+(users|downloads)\b)",
    re.I,
)
STOPWORDS = set(
    """a an and are as at be by can for from has have in into is it its of on or our that the this to with you your
    we will all app apps use using more not no so if any each also just get one up out about how what when which who
    এবং ও আর এই সেই যে করে করুন জন্য থেকে একটি আপনার আমাদের সব কোন না হয়""".split()
)
SECTION_RE = re.compile(r"^\s*#*\s*(title|app name|short description|full description|description)\s*:?\s*$", re.I)


def parse_text(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("{"):
        data = json.loads(stripped)
        return {k: str(data.get(k, "") or "") for k in LIMITS}
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        m = SECTION_RE.match(line)
        inline = re.match(r"^\s*(title|short description|full description)\s*:\s*(\S.*)$", line, re.I)
        if m:
            name = m.group(1).lower()
            current = {"app name": "title", "description": "full_description"}.get(name, name.replace(" ", "_"))
            sections[current] = []
        elif inline:
            current = inline.group(1).lower().replace(" ", "_")
            sections[current] = [inline.group(2)]
        elif current:
            sections[current].append(line)
    return {k: "\n".join(sections.get(k, [])).strip() for k in LIMITS}


def keyword_density(text: str, top: int = 10) -> list[tuple[str, int, float]]:
    words = [w.lower() for w in re.findall(r"[^\W\d_][\w'-]*", text)]
    total = len(words) or 1
    counts = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    return [(w, c, round(100 * c / total, 1)) for w, c in counts.most_common(top)]


def lint(
    listing: dict,
    keywords: list[str] | None = None,
    brand: list[str] | None = None,
    max_repeat: int = 6,
    max_density: float = 3.0,
) -> dict:
    findings: list[dict] = []
    brand_l = {b.lower() for b in (brand or [])}

    def add(sev, field, msg, fix):
        findings.append({"severity": sev, "field": field, "issue": msg, "fix": fix})

    for field, limit in LIMITS.items():
        value = listing.get(field, "")
        n = len(value)
        if not value:
            add("error", field, "missing", f"write the {field.replace('_', ' ')}")
        elif n > limit:
            add("error", field, f"{n} characters (limit {limit})", f"cut {n - limit} characters")
        for m in PLACEHOLDER_RE.finditer(value):
            add("error", field, f"placeholder left in text: {m.group(0)!r}", "replace it with real text")
    for field in ("title", "short_description"):
        value = listing.get(field, "")
        for m in PROMO_RE.finditer(value):
            term = m.group(0)
            if term.lower() in brand_l:
                continue
            add(
                "warning",
                field,
                f"promotional or ranking term {term!r}",
                "Play metadata policy bars ranking, price and promotion claims here; remove it",
            )
        if EMOJI_RE.search(value):
            add("warning", field, "emoji in " + field.replace("_", " "), "remove emoji and emoticons")
        if REPEAT_SYMBOL_RE.search(value):
            add("warning", field, "repeated special characters", "use plain punctuation")
        for m in CAPS_RE.finditer(value):
            if m.group(0).lower() not in brand_l:
                add(
                    "warning",
                    field,
                    f"ALL CAPS word {m.group(0)!r}",
                    "use normal capitalisation unless it is the brand",
                )
    title = listing.get("title", "")
    if re.search(r"\s[-|:]\s.*\s[-|:]\s", title):
        add("info", "title", "title looks like a keyword list", "use the brand plus one short descriptor")
    full = listing.get("full_description", "")
    for m in TESTIMONIAL_RE.finditer(full):
        add(
            "warning",
            "full_description",
            f"testimonial, rating or download claim {m.group(0)!r}",
            "Play bars unattributed testimonials and performance claims; remove or attribute and substantiate",
        )
    for m in PROMO_RE.finditer(full):
        if m.group(0).lower() in {"best", "#1", "no.1", "no 1", "number one", "সেরা", "এক নম্বর"}:
            add("info", "full_description", f"superlative {m.group(0)!r}", "back it up or soften it")
    if EMOJI_RE.findall(full) and len(EMOJI_RE.findall(full)) > 10:
        add("warning", "full_description", "many emoji", "keep emoji sparse; they read as spam")
    density = keyword_density(full)
    for word, count, pct in density:
        if count >= max_repeat and pct > max_density:
            add(
                "warning",
                "full_description",
                f"keyword stuffing: {word!r} x{count} ({pct}% of words)",
                "write naturally; repeat a keyword a few times at most",
            )
    coverage = {}
    for kw in keywords or []:
        k = kw.lower()
        coverage[kw] = {f: k in listing.get(f, "").lower() for f in LIMITS}
        if not any(coverage[kw].values()):
            add("info", "keywords", f"target keyword {kw!r} not used", "use it once in the short or full description")
    return {
        "lengths": {f: {"chars": len(listing.get(f, "")), "limit": lim} for f, lim in LIMITS.items()},
        "findings": findings,
        "top_keywords": [{"word": w, "count": c, "percent": p} for w, c, p in density],
        "keyword_coverage": coverage,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", help="listing JSON or Markdown file, or - for stdin")
    p.add_argument("--keywords", default="", help="comma-separated target keywords to check coverage")
    p.add_argument("--brand", default="", help="comma-separated brand words allowed in caps or that look promotional")
    p.add_argument("--max-repeat", type=int, default=6, help="repeat count that starts a stuffing check (default 6)")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        text = sys.stdin.read() if args.path == "-" else Path(args.path).read_text(encoding="utf-8")
        listing = parse_text(text)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    split = lambda s: [x.strip() for x in s.split(",") if x.strip()]  # noqa: E731
    r = lint(listing, split(args.keywords), split(args.brand), args.max_repeat)
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        for f, v in r["lengths"].items():
            print(f"{f}: {v['chars']}/{v['limit']}")
        for f in r["findings"]:
            print(f"[{f['severity'].upper()}] {f['field']}: {f['issue']}  fix: {f['fix']}")
        if r["keyword_coverage"]:
            print("keyword coverage:")
            for kw, where in r["keyword_coverage"].items():
                used = ", ".join(k for k, v in where.items() if v) or "none"
                print(f"  {kw}: {used}")
        if not r["findings"]:
            print("OK: no findings")
    return 1 if any(f["severity"] in ("error", "warning") for f in r["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
