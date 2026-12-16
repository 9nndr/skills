"""Tests for tools/relationship_tests.py."""

from __future__ import annotations

import numpy as np
import pandas as pd

from tools.relationship_tests import (
    anova_test,
    cramers_v,
    pearson_test,
    point_biserial_test,
    relationship_discovery,
    relationship_matrix,
    select_relationship_test,
    spearman_test,
)


def test_pearson_strong_linear(rng):
    x = np.linspace(0, 100, 200)
    y = 2 * x + 5 + rng.normal(0, 0.1, 200)
    res = pearson_test(pd.Series(x), pd.Series(y))
    assert res["statistic"] is not None
    assert abs(res["statistic"]) > 0.99
    assert res["strength"] == "strong"
    assert res["confidence_interval_95"] is not None


def test_pearson_insufficient_variance():
    res = pearson_test(pd.Series([1.0, 1.0, 1.0]), pd.Series([1.0, 2.0, 3.0]))
    assert res["statistic"] is None


def test_spearman_monotonic():
    x = pd.Series(np.arange(50.0))
    y = pd.Series(np.exp(np.arange(50.0)))
    res = spearman_test(x, y)
    assert abs(res["statistic"] - 1.0) < 1e-6


def test_cramers_v_constant():
    res = cramers_v(pd.Series(["a"] * 20), pd.Series(["x", "y"] * 10))
    assert res["statistic"] == 0.0


def test_cramers_v_associated():
    a = pd.Series(["x"] * 50 + ["y"] * 50)
    b = pd.Series(["p"] * 50 + ["q"] * 50)
    res = cramers_v(a, b)
    assert res["statistic"] > 0.9


def test_anova_basic():
    g = pd.Series(["a"] * 30 + ["b"] * 30 + ["c"] * 30)
    v = pd.Series(
        list(np.random.default_rng(1).normal(0, 1, 30))
        + list(np.random.default_rng(2).normal(10, 1, 30))
        + list(np.random.default_rng(3).normal(20, 1, 30))
    )
    res = anova_test(v, g)
    assert res["statistic"] is not None
    assert res["p_value"] < 0.05
    assert res["effect_size_name"] == "eta_squared"


def test_point_biserial():
    b = pd.Series([0] * 50 + [1] * 50)
    v = pd.Series([0.0] * 50 + [10.0] * 50)
    res = point_biserial_test(b, v)
    assert abs(res["statistic"]) > 0.9


def test_select_relationship_test_table():
    assert select_relationship_test("numeric_continuous", "numeric_continuous") == "pearson"
    assert select_relationship_test("boolean", "numeric_continuous") == "point_biserial"
    assert select_relationship_test("categorical_nominal", "categorical_nominal") == "cramers_v"
    assert select_relationship_test("categorical_ordinal", "numeric_continuous") == "anova"


def test_relationship_matrix_pairs(mixed_df):
    m = relationship_matrix(mixed_df)
    assert "age|income" in m["pairs"]
    assert any("pearson" in str(e["test_selected"]) for e in m["pairs"].values())


def test_relationship_discovery_orders_by_effect(numeric_df):
    rd = relationship_discovery(numeric_df)
    effs = [r["abs_effect_size"] for r in rd["strongest_relationships"]]
    assert effs == sorted(effs, reverse=True)


def test_relationship_discovery_next_steps(mixed_df):
    rd = relationship_discovery(mixed_df)
    assert isinstance(rd["next_steps"], list) and len(rd["next_steps"]) >= 1
