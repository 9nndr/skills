"""Self-improving knowledge updater for the Comprehensive Data Analysis skill.

Pipeline
--------
1. Fetch candidate papers from configured sources (arXiv RSS, source pages).
2. Parse structured metadata: title, authors, year, venue, DOI/URL, abstract.
3. Score entries by recency x keyword relevance.
4. Deduplicate using a stable URL/DOI hash.
5. Append scored, dated entries to ``SECOND-BRAIN-KNOWLEDGE-PAPER.md``.

The tool is intentionally defensive: if ``crawl4ai``/``feedparser`` or the
network is unavailable, it logs a warning and returns gracefully, allowing the
harness to fall back to the existing knowledge base (graceful degradation).

Run manually:

    python -m tools.knowledge_updater

Schedule in production with cron / systemd timer / GitHub Actions.
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import re
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

from config import Settings, get_settings

try:
    import feedparser  # type: ignore
except Exception:  # pragma: no cover - import failure handled gracefully
    feedparser = None  # type: ignore[assignment]

try:
    from crawl4ai import WebCrawler  # type: ignore
except Exception:  # pragma: no cover - import failure handled gracefully
    WebCrawler = None  # type: ignore[assignment,misc]


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class KnowledgeEntry:
    """A single normalized knowledge-base entry."""

    title: str
    url: str
    authors: str = "n/a"
    year: int | None = None
    venue: str = "n/a"
    abstract: str = ""
    source: str = "unknown"


@dataclass
class ScoredEntry:
    """Entry bundled with its computed relevance score."""

    entry: KnowledgeEntry
    score: float


def _normalize_url(url: str) -> str:
    """Return a stable URL string for hashing and comparison."""
    url = url.strip()
    if match := re.search(r"arxiv\.org/(?:abs|pdf)/(\d+\.\d+(?:v\d+)?)", url, re.I):
        return f"https://arxiv.org/abs/{match.group(1).lower()}"
    return url


def _url_hash(url: str) -> str:
    """Return a short, stable SHA-256 hash for deduplication."""
    return hashlib.sha256(_normalize_url(url).encode("utf-8")).hexdigest()[:16]


def load_seen_hashes(brain_path: Path) -> set[str]:
    """Load hashes already recorded in the knowledge base."""
    if not brain_path.exists():
        return set()
    text = brain_path.read_text(encoding="utf-8")
    return set(re.findall(r"<!--hash:([0-9a-f]{16})-->", text))


def relevance_score(entry: KnowledgeEntry, settings: Settings) -> float:
    """Score an entry by recency + keyword relevance (additive, never zeros out
    foundational/older papers).

    Recency decays linearly over ``settings.recency_horizon_years`` but is
    floored at 0.25 so classic references (e.g., Tukey 1977, Rubin 1976) are
    not discarded purely for age. Relevance counts domain-keyword hits in the
    title and abstract, with title matches counted double and normalized
    against a small fixed cap so a single precise title hit (e.g.,
    "Isolation Forest") is meaningful.
    """
    year = entry.year
    now = date.today().year
    if year and 1900 <= year <= now + 1:
        recency = max(0.25, 1.0 - (now - year) / settings.recency_horizon_years)
    else:
        recency = 0.3

    text = f"{entry.title} {entry.abstract}".lower()
    title_lower = entry.title.lower()
    total_hits = sum(1 for kw in settings.domain_keywords if kw.lower() in text)
    title_hits = sum(1 for kw in settings.domain_keywords if kw.lower() in title_lower)
    weighted = title_hits + total_hits
    rel = min(1.0, weighted / 3.0)
    if total_hits == 0:
        # Topically unrelated entries should never score high on recency alone.
        return round(0.1 * recency, 3)
    return round(0.5 * recency + 0.5 * rel, 3)


def _extract_year(text: str) -> int | None:
    """Best-effort year extraction from arbitrary text."""
    if not text:
        return None
    now = date.today().year
    candidates = [int(m) for m in re.findall(r"\b(19\d{2}|20\d{2})\b", text)]
    valid = [y for y in candidates if 1900 <= y <= now + 1]
    return valid[0] if valid else None


def _clean_text(text: str, max_length: int) -> str:
    """Collapse whitespace and truncate text safely."""
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) > max_length:
        text = text[: max_length - 3].rsplit(" ", 1)[0] + "..."
    return text


def fetch_arxiv_rss(category: str, settings: Settings) -> Sequence[KnowledgeEntry]:
    """Fetch recent entries from an arXiv RSS category feed (graceful fallback)."""
    if feedparser is None:
        logger.warning("feedparser unavailable; skipping arXiv RSS fetch for %s", category)
        return []

    url = f"https://arxiv.org/rss/{category}"
    logger.info("Fetching arXiv RSS: %s", url)
    try:
        feed = feedparser.parse(url)
    except Exception as exc:  # pragma: no cover - network failure
        logger.warning("arXiv RSS %s fetch failed: %s", category, exc)
        return []

    entries: list[KnowledgeEntry] = []
    for item in feed.get("entries", []):
        title = item.get("title", "Untitled").strip()
        link = item.get("link", "").strip()
        if not link:
            continue
        abstract = _clean_text(item.get("summary", ""), settings.max_abstract_length)
        authors = ", ".join(a.get("name", "").strip() for a in item.get("authors", []))
        year = _extract_year(item.get("published", ""))
        entries.append(
            KnowledgeEntry(
                title=title,
                url=link,
                authors=authors or "n/a",
                year=year,
                venue=f"arXiv:{category}",
                abstract=abstract,
                source=f"arxiv-rss:{category}",
            )
        )
    logger.info("Parsed %d entries from %s", len(entries), url)
    return entries


def fetch_arxiv_crawl(category: str, settings: Settings) -> Sequence[KnowledgeEntry]:
    """Fetch recent arXiv listing ids using crawl4ai (HTML fallback path)."""
    if WebCrawler is None:
        logger.debug("crawl4ai unavailable; skipping crawl for %s", category)
        return []

    url = f"https://arxiv.org/list/{category}/recent"
    logger.info("Crawling arXiv listing: %s", url)
    try:
        crawler = WebCrawler()
        crawler.warmup()
        result = crawler.run(url=url)
        markdown = getattr(result, "markdown", "") or ""
    except Exception as exc:  # pragma: no cover - network/crawl failure
        logger.warning("arXiv crawl %s failed: %s", category, exc)
        return []

    entries: list[KnowledgeEntry] = []
    for match in re.finditer(r"arXiv:(\d+\.\d+(?:v\d+)?)", markdown):
        aid = match.group(1)
        entries.append(
            KnowledgeEntry(
                title=f"arXiv:{aid}",
                url=f"https://arxiv.org/abs/{aid}",
                authors="n/a",
                year=date.today().year,
                venue=f"arXiv:{category}",
                abstract="",
                source=f"arxiv-crawl:{category}",
            )
        )
    return entries


def fetch_source_pages(settings: Settings) -> Sequence[KnowledgeEntry]:
    """Scan configured authoritative source pages; graceful when offline."""
    entries: list[KnowledgeEntry] = []
    for url in settings.source_urls:
        preview = ""
        if WebCrawler is not None:
            try:
                crawler = WebCrawler()
                crawler.warmup()
                result = crawler.run(url=url)
                preview = _clean_text(
                    getattr(result, "markdown", "") or "", settings.max_abstract_length
                )
            except Exception as exc:  # pragma: no cover - network failure
                logger.warning("Source page crawl failed for %s: %s", url, exc)
        entries.append(
            KnowledgeEntry(
                title=f"Source scan: {url}",
                url=url,
                authors="n/a",
                year=date.today().year,
                venue="Authoritative source",
                abstract=preview or "Canonical authoritative source for EDA methodology.",
                source="source-page",
            )
        )
    return entries


def fetch_entries(settings: Settings) -> Sequence[KnowledgeEntry]:
    """Collect candidate entries from all configured sources."""
    entries: list[KnowledgeEntry] = []
    if settings.flags.enable_knowledge_updater:
        for category in settings.arxiv_categories:
            entries.extend(fetch_arxiv_rss(category, settings))
            entries.extend(fetch_arxiv_crawl(category, settings))
        entries.extend(fetch_source_pages(settings))
    else:
        logger.info("knowledge_updater disabled via feature flag")
    logger.info("Fetched %d total candidate entries", len(entries))
    return entries


def append_entries(
    entries: Iterable[KnowledgeEntry],
    settings: Settings,
    today: date | None = None,
) -> int:
    """Append new, deduplicated, scored entries to the knowledge base.

    Returns the number of entries appended.
    """
    seen = load_seen_hashes(settings.knowledge_path)
    today = today or date.today()

    scored: list[ScoredEntry] = []
    for entry in entries:
        if not entry.url:
            continue
        h = _url_hash(entry.url)
        if h in seen:
            logger.debug("Skipping duplicate: %s", entry.url)
            continue
        seen.add(h)
        score = relevance_score(entry, settings)
        if score < settings.min_relevance_score:
            logger.debug(
                "Skipping low-relevance entry (%s < %s): %s",
                score,
                settings.min_relevance_score,
                entry.url,
            )
            continue
        scored.append(ScoredEntry(entry=entry, score=score))

    scored.sort(key=lambda x: x.score, reverse=True)

    if not scored:
        logger.info("No new entries to append.")
        return 0

    blocks: list[str] = []
    for se in scored:
        e = se.entry
        abstract = _clean_text(e.abstract, settings.max_abstract_length) or "(abstract pending)"
        blocks.append(
            f"### [{today.isoformat()}] {_clean_text(e.title, 200)}\n"
            f"- Authors: {_clean_text(e.authors, 200) or 'n/a'}\n"
            f"- Year: {e.year or 'n/a'}\n"
            f"- Venue: {_clean_text(e.venue, 200)}\n"
            f"- Link: {e.url}\n"
            f"- Relevance score: {se.score}\n"
            f"- Source: {e.source}\n"
            f"- Key findings: {abstract}\n"
            f"<!--hash:{_url_hash(e.url)}-->"
        )

    header = f"\n\n## Automated Crawl Batch -- {today.isoformat()}\n\n"
    body = "\n\n".join(blocks) + "\n"

    settings.knowledge_path.parent.mkdir(parents=True, exist_ok=True)
    with settings.knowledge_path.open("a", encoding="utf-8") as f:
        f.write(header)
        f.write(body)

    logger.info("Appended %d new entries to %s", len(scored), settings.knowledge_path)
    return len(scored)


def run(settings: Settings | None = None) -> int:
    """Execute the full update pipeline; returns the count appended."""
    settings = settings or get_settings()
    logger.info("[knowledge_updater] skill #%s (%s)", settings.skill_id, settings.skill_slug)
    entries = fetch_entries(settings)
    return append_entries(entries, settings)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Refresh the SECOND-BRAIN-KNOWLEDGE-PAPER.md knowledge base."
    )
    parser.add_argument("--brain", type=Path, help="Override knowledge base path.")
    parser.add_argument("--dry-run", action="store_true", help="Fetch/score but do not write.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging.")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    try:
        settings = get_settings()
        if args.brain:
            settings = replace(settings, knowledge_path=args.brain)

        if args.dry_run:
            logger.info("Dry run: fetching only, no writes.")
            entries = fetch_entries(settings)
            scored = sorted(
                (ScoredEntry(entry=e, score=relevance_score(e, settings)) for e in entries),
                key=lambda x: x.score,
                reverse=True,
            )
            for se in scored[:20]:
                print(f"{se.score:.3f} | {se.entry.title} | {se.entry.url}")
            return 0

        appended = run(settings)
        logger.info("Knowledge update complete (%d new entries).", appended)
    except Exception as exc:
        logger.exception("Knowledge update failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
