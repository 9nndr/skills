"""Seed/refresh the SECOND-BRAIN-KNOWLEDGE-PAPER.md knowledge base.

Runs the self-improving knowledge updater pipeline (arXiv RSS + source pages),
scoring and deduplicating entries before appending. Degrades gracefully when
offline or when optional crawlers are unavailable.

Usage:
    python -m scripts.seed_knowledge_base            # refresh from sources
    python -m scripts.seed_knowledge_base --dry-run   # score only, no writes
    python -m scripts.seed_knowledge_base --brain /path/to/file.md
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from tools.knowledge_updater import KnowledgeEntry, append_entries, fetch_entries, relevance_score

logger = logging.getLogger("seed_knowledge_base")

# Authoritative seed entries used when the network is unavailable, so the
# knowledge base is never empty on first run.
SEED_ENTRIES: list[dict[str, str | int]] = [
    {
        "title": "Exploratory Data Analysis",
        "authors": "John W. Tukey",
        "year": 1977,
        "venue": "Addison-Wesley",
        "url": "https://doi.org/10.1201/9781315134404",
        "abstract": (
            "Founding text of the EDA discipline: stem-and-leaf, "
            "box-and-whisker plots, robust summaries, and the philosophy of "
            "looking before assuming."
        ),
    },
    {
        "title": "The Grammar of Graphics (2nd ed.)",
        "authors": "Leland Wilkinson",
        "year": 2005,
        "venue": "Springer",
        "url": "https://doi.org/10.1007/0-387-28695-0",
        "abstract": (
            "Formal theory behind principled chart construction and data "
            "visualization: aesthetics, geometries, scales, coordinates, "
            "facets. Underpins grammar-of-graphics chart selection."
        ),
    },
    {
        "title": "Inference and Missing Data",
        "authors": "Donald B. Rubin",
        "year": 1976,
        "venue": "Biometrika 63(3)",
        "url": "https://doi.org/10.1093/biomet/63.3.581",
        "abstract": "Origin of the MCAR/MAR/MNAR missing-data taxonomy.",
    },
    {
        "title": "Isolation Forest",
        "authors": "Fei Tony Liu, Kai Ming Ting, Zhi-Hua Zhou",
        "year": 2008,
        "venue": "IEEE ICDM",
        "url": "https://doi.org/10.1109/ICDM.2008.17",
        "abstract": "Model-based anomaly detection isolating observations via random partitions.",
    },
    {
        "title": "Statistical Power Analysis for the Behavioral Sciences",
        "authors": "Jacob Cohen",
        "year": 1988,
        "venue": "Lawrence Erlbaum",
        "url": "https://doi.org/10.4324/9780203771587",
        "abstract": (
            "Standard effect size interpretation thresholds "
            "(small/medium/large) for r, d, eta-squared; canonical reference "
            "for correlation, anova, and normality reporting."
        ),
    },
    {
        "title": "The CRISP-DM Model: The New Blueprint for Data Mining",
        "authors": "Colin Shearer",
        "year": 2000,
        "venue": "Journal of Data Warehousing 5(4)",
        "url": "https://doi.org/10.1007/10751174_11",
        "abstract": "Standard industry workflow including the data-understanding phase checklist.",
    },
]


def _seed_entries() -> list[KnowledgeEntry]:
    entries: list[KnowledgeEntry] = []
    for e in SEED_ENTRIES:
        entries.append(
            KnowledgeEntry(
                title=str(e["title"]),
                url=str(e["url"]),
                authors=str(e["authors"]),
                year=int(e["year"]),
                venue=str(e["venue"]),
                abstract=str(e["abstract"]),
                source="authoritative-seed",
            )
        )
    return entries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seed/refresh the EDA knowledge base.")
    parser.add_argument("--brain", type=Path, help="Override knowledge base path.")
    parser.add_argument("--dry-run", action="store_true", help="Score only; do not write.")
    parser.add_argument(
        "--seeds-only", action="store_true", help="Append authoritative seed entries only."
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    from dataclasses import replace

    from config import get_settings

    settings = get_settings()
    if args.brain:
        settings = replace(settings, knowledge_path=args.brain)

    if args.seeds_only:
        entries = _seed_entries()
    else:
        entries = list(fetch_entries(settings))
        entries.extend(_seed_entries())

    if args.dry_run:
        for e in sorted(entries, key=lambda x: relevance_score(x, settings), reverse=True):
            print(f"{relevance_score(e, settings):.3f} | {e.title} | {e.url}")
        return 0

    appended = append_entries(entries, settings)
    logger.info(
        "Seeded/refreshed knowledge base: %d new entries at %s", appended, settings.knowledge_path
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
