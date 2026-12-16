"""Tests for tools/report_writer.py."""

from __future__ import annotations

import json

from config import OutputFormat
from tools.report_writer import render_html, render_markdown, render_report


def test_markdown_contains_sections(valid_artifact):
    md = render_markdown(valid_artifact)
    assert "# EDA Report" in md
    assert "Executive summary" in md
    assert "Descriptive statistics" in md
    assert "Missing-data diagnostics" in md
    assert "Outliers" in md
    assert "Relationships" in md
    assert "Data-quality flags" in md
    assert "Modeling suggestions" in md
    assert "Frameworks cited" in md


def test_markdown_quotes_artifact_numbers(valid_artifact):
    md = render_markdown(valid_artifact)
    assert str(valid_artifact["dataset"]["n_rows"]) in md
    assert valid_artifact["confidence"] in md
    assert valid_artifact["key_findings"][0] in md


def test_html_is_well_formed(valid_artifact):
    html_doc = render_html(valid_artifact)
    assert html_doc.startswith("<!DOCTYPE html>")
    assert "</html>" in html_doc


def test_render_report_json(valid_artifact):
    text = render_report(valid_artifact, fmt=OutputFormat.json)
    data = json.loads(text)
    assert data["schema_version"] == "eda-report-artifact/v1"


def test_render_report_default_markdown(valid_artifact):
    text = render_report(valid_artifact, fmt="markdown")
    assert "# EDA Report" in text


def test_render_report_html_str(valid_artifact):
    text = render_report(valid_artifact, fmt="html")
    assert text.startswith("<!DOCTYPE html>")


def test_markdown_empty_dataset_artifact():
    import pandas as pd

    from tools.pipeline import run_eda

    art = run_eda(pd.DataFrame())
    md = render_markdown(art)
    assert "EDA Report" in md
    assert "n/a" in md or "0" in md


def test_markdown_includes_vif_when_present(settings, mixed_df):
    from tools.pipeline import run_eda

    # force multicollinearity by adding a correlated column
    mixed_df = mixed_df.copy()
    mixed_df["income2"] = mixed_df["income"] * 2 + 1
    art = run_eda(mixed_df, settings=settings)
    md = render_markdown(art)
    if art["relationships"].get("vif", {}).get("flagged"):
        assert "VIF" in md
