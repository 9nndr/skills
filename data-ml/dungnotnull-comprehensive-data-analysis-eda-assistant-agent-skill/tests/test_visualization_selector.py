"""Tests for tools/visualization_selector.py."""

from __future__ import annotations

from tools.statistical_engine import infer_column_kinds
from tools.visualization_selector import (
    build_chart_catalog,
    recommend_bivariate_chart,
    recommend_univariate_chart,
    render_charts,
)


def test_univariate_histogram_for_continuous(mixed_df):
    profiles = infer_column_kinds(mixed_df)
    assert recommend_univariate_chart(profiles["income"])["chart"] == "histogram"
    assert recommend_univariate_chart(profiles["city"])["chart"] == "bar"
    assert recommend_univariate_chart(profiles["active"])["chart"] == "bar"
    assert recommend_univariate_chart(profiles["joined"])["chart"] == "line"
    assert recommend_univariate_chart(profiles["customer_id"])["chart"] == "none"


def test_bivariate_selection(mixed_df):
    profiles = infer_column_kinds(mixed_df)
    a = profiles["age"]
    b = profiles["income"]
    assert recommend_bivariate_chart(a, b)["chart"] == "scatter"
    assert recommend_bivariate_chart(profiles["city"], profiles["age"])["chart"] == "box"


def test_build_catalog(mixed_df):
    cat = build_chart_catalog(mixed_df)
    assert "univariate" in cat and "bivariate" in cat and "multivariate" in cat
    assert "correlation_heatmap" in cat["multivariate"]


def test_render_charts_disabled(settings, mixed_df):
    from dataclasses import replace

    s = replace(settings, flags=replace(settings.flags, enable_visualization_render=False))
    out = render_charts(mixed_df, None, None, s)
    assert out["enabled"] is False
    assert out["skipped"]


def test_render_charts_enabled(tmp_path, settings, mixed_df):
    out_dir = tmp_path / "charts"
    out = render_charts(mixed_df, None, out_dir, settings)
    assert out["enabled"] is True
    assert out["files"], "expected at least one rendered chart"
    for p in out["files"].values():
        import os

        assert os.path.exists(p)
