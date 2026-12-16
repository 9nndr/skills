"""Tests for tools/outlier_detection.py."""

from __future__ import annotations

import pandas as pd

from tools.outlier_detection import (
    detect_outliers,
    iqr_outliers,
    modified_zscore_outliers,
    zscore_outliers,
)


def test_iqr_detects_injected_outliers():
    s = pd.Series(list(range(0, 50)) + [1000, -500, 999], name="x")
    res = iqr_outliers(s)
    assert res["n_outliers"] >= 2
    assert res["lower_bound"] is not None
    assert res["upper_bound"] < 1000


def test_iqr_too_few_values():
    s = pd.Series([1.0, 2.0, 3.0], name="x")
    res = iqr_outliers(s)
    assert res["n_outliers"] == 0
    assert "note" in res


def test_modified_zscore_constant_column():
    s = pd.Series([5.0] * 20, name="x")
    res = modified_zscore_outliers(s)
    assert res["n_outliers"] == 0


def test_zscore_detects():
    s = pd.Series(list(range(0, 50)) + [500.0], name="x")
    res = zscore_outliers(s)
    assert res["n_outliers"] >= 1


def test_zscore_zero_variance():
    s = pd.Series([3.0] * 30, name="x")
    res = zscore_outliers(s)
    assert res["n_outliers"] == 0
    assert "note" in res


def test_detect_outliers_reconciliation(numeric_df):
    od = detect_outliers(numeric_df)
    assert "y" in od["per_column"]
    col = od["per_column"]["y"]
    assert "iqr" in col and "modified_zscore" in col and "zscore" in col
    assert col["union_count"] >= col["consensus_count"]


def test_isolation_forest_runs(numeric_df):
    od = detect_outliers(numeric_df)
    assert od["isolation_forest"]["enabled"] is True
    assert od["isolation_forest"]["n_anomalies"] > 0


def test_isolation_forest_disabled_flag(settings, numeric_df):
    from dataclasses import replace

    s = replace(settings, flags=replace(settings.flags, enable_isolation_forest=False))
    from tools.outlier_detection import isolation_forest_outliers

    res = isolation_forest_outliers(numeric_df, s.thresholds, s)
    assert res["enabled"] is False
    assert res["n_anomalies"] == 0


def test_isolation_forest_too_few_numeric():
    df = pd.DataFrame({"c": ["a", "b", "c"] * 5})
    from tools.outlier_detection import isolation_forest_outliers

    res = isolation_forest_outliers(df)
    assert res["n_anomalies"] == 0
    assert "note" in res
