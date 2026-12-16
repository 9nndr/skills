"""Tests for tools/missing_data.py."""

from __future__ import annotations

import numpy as np
import pandas as pd

from tools.missing_data import (
    classify_missingness_mechanism,
    little_mcar_test,
    missing_data_report,
    missingness_correlation,
    missingness_summary,
)


def test_summary_no_missing(numeric_df):
    s = missingness_summary(numeric_df)
    assert s["overall_missing_pct"] == 0
    assert s["columns_with_missing"] == []


def test_summary_with_missing(mixed_df):
    s = missingness_summary(mixed_df)
    assert "income" in s["columns_with_missing"]
    assert s["per_column"]["income"]["missing"] > 0


def test_missingness_correlation_few_cols(numeric_df):
    c = missingness_correlation(numeric_df)
    assert c["matrix"] == {}
    assert "note" in c


def test_little_mcar_no_missing(numeric_df):
    res = little_mcar_test(numeric_df)
    assert res["decision"] == "fail_to_reject_mcar"
    assert res["p_value"] == 1.0


def test_little_mcar_empty(empty_df):
    res = little_mcar_test(empty_df)
    assert res["decision"] == "not_applicable"


def test_little_mcar_with_missing(mixed_df):
    res = little_mcar_test(mixed_df)
    assert res["decision"] in {"reject_mcar", "fail_to_reject_mcar", "inconclusive"}
    assert res["statistic"] is not None


def test_classify_mechanism_mnar_caveat_present(mixed_df):
    cls = classify_missingness_mechanism(mixed_df)
    assert "income" in cls
    assert cls["income"]["mechanism"] in {"MCAR", "MAR"}
    assert "mnar_caveat" in cls["income"]
    assert cls["income"]["evidence"] is not None or cls["income"]["mechanism"] == "MCAR"


def test_mar_detected_when_missingness_associated(rng):
    rng = np.random.default_rng(0)
    n = 300
    x = rng.normal(0, 1, n)
    # missingness in y depends on x (MAR)
    prob_missing = 1 / (1 + np.exp(-x))
    missing = rng.random(n) < prob_missing
    y = rng.normal(0, 1, n)
    y[missing] = np.nan
    df = pd.DataFrame({"x": x, "y": y, "z": rng.normal(0, 1, n)})
    cls = classify_missingness_mechanism(df)
    assert cls["y"]["mechanism"] == "MAR"
    assert cls["y"]["evidence"]


def test_full_report_shape(mixed_df):
    rep = missing_data_report(mixed_df)
    for key in (
        "summary",
        "missingness_correlation",
        "little_mcar_test",
        "mechanism_classification",
        "high_missing_columns",
        "recommendation",
    ):
        assert key in rep


def test_report_recommendation_no_missing(numeric_df):
    rep = missing_data_report(numeric_df)
    assert any("No missingness" in r for r in rep["recommendation"])
