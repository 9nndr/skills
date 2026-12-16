"""Tests for tools/knowledge_updater.py (network-free)."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

from tools.knowledge_updater import (
    KnowledgeEntry,
    _clean_text,
    _extract_year,
    _normalize_url,
    _url_hash,
    append_entries,
    load_seen_hashes,
    relevance_score,
    run,
)


class TestUrlUtils:
    def test_normalize_arxiv(self):
        assert (
            _normalize_url("https://arxiv.org/pdf/2101.00001.pdf")
            == "https://arxiv.org/abs/2101.00001"
        )

    def test_hash_stable(self):
        assert _url_hash("https://arxiv.org/pdf/2101.00001.pdf") == _url_hash(
            "https://arxiv.org/abs/2101.00001"
        )

    def test_hash_length(self):
        assert len(_url_hash("https://example.com")) == 16


class TestTextUtils:
    def test_extract_year(self):
        assert _extract_year("Published 2023-05-01") == 2023
        assert _extract_year("9999") is None

    def test_clean_text(self):
        assert _clean_text("a\nb  c", 100) == "a b c"
        out = _clean_text("word " * 100, 20)
        assert len(out) <= 20 and out.endswith("...")


class TestRelevance:
    def test_foundational_paper_not_zeroed(self, settings):
        entry = KnowledgeEntry(
            title="Exploratory Data Analysis",
            url="https://arxiv.org/abs/1977.1",
            year=1977,
            abstract="Founding text of the EDA discipline, tukey, box plots.",
        )
        score = relevance_score(entry, settings)
        assert score > 0.15

    def test_unrelated_paper_low(self, settings):
        entry = KnowledgeEntry(
            title="Marine biology of coral reefs",
            url="https://example.com/x",
            year=2024,
            abstract="reefs",
        )
        assert relevance_score(entry, settings) < 0.2


class TestAppend:
    def test_appends_and_dedupes(self, settings):
        e = KnowledgeEntry(
            title="Tukey EDA tukey",
            url="https://example.com/eda",
            year=1977,
            abstract="exploratory data analysis tukey",
        )
        assert append_entries([e], settings, today=date(2026, 1, 1)) == 1
        assert append_entries([e], settings, today=date(2026, 1, 1)) == 0
        assert settings.knowledge_path.exists()
        text = settings.knowledge_path.read_text(encoding="utf-8")
        assert "<!--hash:" in text

    def test_skips_no_url(self, settings):
        e = KnowledgeEntry(title="x", url="", year=2024)
        assert append_entries([e], settings, today=date(2026, 1, 1)) == 0

    def test_creates_parent_dir(self, tmp_path):
        from dataclasses import replace

        from config import get_settings

        s = replace(get_settings(), knowledge_path=tmp_path / "nested" / "brain.md")
        e = KnowledgeEntry(
            title="Exploratory Data Analysis tukey",
            url="https://example.com/y",
            year=1977,
            abstract="exploratory data analysis",
        )
        assert append_entries([e], s, today=date(2026, 1, 1)) == 1
        assert s.knowledge_path.exists()


class TestRun:
    def test_run_appends(self, settings):
        e = KnowledgeEntry(
            title="Exploratory Data Analysis tukey",
            url="https://example.com/z",
            year=1977,
            abstract="exploratory data analysis tukey",
        )
        with patch("tools.knowledge_updater.fetch_entries", return_value=[e]):
            assert run(settings) == 1

    def test_run_empty(self, settings):
        with patch("tools.knowledge_updater.fetch_entries", return_value=[]):
            assert run(settings) == 0


class TestSeenHashes:
    def test_load(self, tmp_path):
        p = tmp_path / "b.md"
        p.write_text("<!--hash:abc123def4567890-->\n", encoding="utf-8")
        assert load_seen_hashes(p) == {"abc123def4567890"}

    def test_missing(self, tmp_path):
        assert load_seen_hashes(tmp_path / "nope.md") == set()
