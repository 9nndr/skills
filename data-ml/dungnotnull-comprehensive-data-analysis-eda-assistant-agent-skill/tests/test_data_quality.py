"""Tests for tools/data_quality.py."""

from __future__ import annotations

import pandas as pd

from tools.data_quality import (
    compute_data_quality_flags,
    flag_class_imbalance,
    flag_duplicates,
    flag_identifier_leakage,
    flag_missingness,
)


def test_flag_duplicates():
    df = pd.DataFrame({"a": [1, 1, 2, 3, 3, 3]})
    flags = flag_duplicates(df, type("T", (), {"duplicate_flag_threshold": 0.05})())
    assert any(f["id"] == "duplicate_rows" for f in flags)


def test_flag_missingness():
    summary = {"per_column": {"x": {"missing_pct": 0.5}, "y": {"missing_pct": 0.05}}}
    th = type("T", (), {"missing_high_rate_threshold": 0.4})()
    flags = flag_missingness(summary, th)
    assert any(f["id"] == "high_missing" for f in flags)
    assert any(f["id"] == "some_missing" for f in flags)


def test_flag_identifier_leakage(mixed_df):
    from config import get_settings
    from tools.statistical_engine import infer_column_kinds

    profiles = infer_column_kinds(mixed_df, get_settings().thresholds)
    th = get_settings().thresholds
    flags = flag_identifier_leakage(mixed_df, profiles, th)
    ids = [f["id"] for f in flags]
    assert "identifier_leakage_risk" in ids
    assert any(f["columns"] == ["customer_id"] for f in flags)


def test_flag_class_imbalance():
    df = pd.DataFrame({"c": ["a"] * 95 + ["b"] * 5})
    from config import get_settings
    from tools.statistical_engine import infer_column_kinds

    profiles = infer_column_kinds(df, get_settings().thresholds)
    th = get_settings().thresholds
    flags = flag_class_imbalance(df, profiles, th)
    assert any(f["severity"] == "critical" for f in flags if f["id"] == "class_imbalance")


def test_compute_flags_ordered_and_dedup(mixed_df):
    flags = compute_data_quality_flags(mixed_df)
    severities = [f["severity"] for f in flags]
    assert severities == sorted(
        severities, key=lambda s: {"critical": 0, "warning": 1, "info": 2}[s]
    )
    keys = [(f["id"], tuple(sorted(f["columns"])), f["message"]) for f in flags]
    assert len(keys) == len(set(keys))


def test_compute_flags_empty(empty_df):
    flags = compute_data_quality_flags(empty_df)
    assert flags == []
