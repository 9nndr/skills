"""Tests for tools/statistical_engine.py."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tools.statistical_engine import (
    compute_descriptive_statistics,
    describe_categorical,
    describe_numeric,
    infer_column_kind,
    infer_column_kinds,
)


def test_infer_kinds_mixed(mixed_df):
    kinds = {n: p.kind for n, p in infer_column_kinds(mixed_df).items()}
    assert kinds["customer_id"] == "identifier"
    assert kinds["age"] == "numeric_discrete"
    assert kinds["income"] == "numeric_continuous"
    assert kinds["score"] == "numeric_continuous"
    assert kinds["city"] == "categorical_nominal"
    assert kinds["active"] == "boolean"
    assert kinds["joined"] == "datetime"


def test_all_unique_float_not_identifier(rng):
    s = pd.Series(rng.normal(0, 1, size=60), name="measurement")
    assert infer_column_kind(s) == "numeric_continuous"


def test_named_id_integer_is_identifier():
    s = pd.Series(range(1, 101), name="user_id")
    assert infer_column_kind(s) == "identifier"


def test_boolean_from_object_strings():
    s = pd.Series(["true", "false", "true", "false"] * 10)
    assert infer_column_kind(s) == "boolean"


def test_datetime_from_strings():
    s = pd.Series(pd.date_range("2022-01-01", periods=40, freq="D").astype(str))
    assert infer_column_kind(s) == "datetime"


def test_describe_numeric_basic(rng):
    s = pd.Series(rng.normal(100, 15, size=200), name="v")
    d = describe_numeric(s)
    assert d["count"] == 200
    assert d["missing"] == 0
    assert 95 < d["mean"] < 105
    assert d["q1"] < d["median"] < d["q3"]
    assert d["iqr"] == pytest.approx(d["q3"] - d["q1"])
    assert d["skewness"] is not None
    assert d["kurtosis_excess"] is not None
    assert "normality" in d and d["normality"] is not None


def test_describe_numeric_all_missing():
    s = pd.Series([np.nan] * 10, name="x")
    d = describe_numeric(s)
    assert d["non_null"] == 0
    assert d["mean"] is None
    assert "note" in d


def test_describe_numeric_single_value():
    s = pd.Series([5.0] * 10, name="x")
    d = describe_numeric(s)
    assert d["std"] == 0.0
    assert d["skewness"] == 0.0


def test_describe_categorical(categorical_df):
    d = describe_categorical(categorical_df["rating"])
    assert d["nunique"] == 4
    assert d["mode"] in {"poor", "fair", "good", "excellent"}
    assert "distribution_top20" in d
    assert sum(d["distribution_top20"].values()) == 80


def test_describe_categorical_constant(constant_df):
    d = describe_categorical(constant_df["s"])
    assert d["nunique"] == 1
    assert "note" in d


def test_compute_descriptive_statistics_summary(mixed_df):
    rep = compute_descriptive_statistics(mixed_df)
    assert rep["summary"]["n_rows"] == 120
    assert rep["summary"]["n_columns"] == 7
    assert "customer_id" in rep["columns"]
    assert rep["columns"]["customer_id"]["kind"] == "identifier"


def test_compute_descriptive_statistics_empty(empty_df):
    rep = compute_descriptive_statistics(empty_df)
    assert "note" in rep
    assert rep["columns"] == {}


def test_compute_descriptive_statistics_all_missing(all_missing_df):
    rep = compute_descriptive_statistics(all_missing_df)
    assert rep["columns"]["a"]["missing"] == 20


def test_json_serializable(mixed_df):
    import json

    rep = compute_descriptive_statistics(mixed_df)
    json.dumps(rep, default=str)
