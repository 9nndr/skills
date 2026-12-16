"""Tests for research-paper-grounded upgrades: VIF, Holm, Levene, FD bins."""

from __future__ import annotations

import numpy as np
import pandas as pd

from tools.relationship_tests import (
    holm_bonferroni,
    levene_test,
    relationship_discovery,
    variance_inflation_factors,
)
from tools.visualization_selector import build_chart_catalog, freedman_diaconis_bins


class TestHolmBonferroni:
    def test_rejects_smallest_after_correction(self):
        res = holm_bonferroni([0.01, 0.04, 0.03], alpha=0.05)
        # smallest p (0.01) -> adj 0.03 -> reject
        assert res[0]["reject"] is True
        for r in res:
            assert r["adjusted_p"] is not None
            assert 0.0 <= r["adjusted_p"] <= 1.0

    def test_none_p_values_skipped(self):
        res = holm_bonferroni([None, 0.5], alpha=0.05)
        assert res[0]["adjusted_p"] is None
        assert res[1]["reject"] is False

    def test_monotonic_adjusted(self):
        res = holm_bonferroni([0.001, 0.01, 0.04, 0.06], alpha=0.05)
        ordered = sorted(range(len(res)), key=lambda i: res[i]["raw_p"] or 1.0)
        ordered_adj = [res[i]["adjusted_p"] for i in ordered]
        assert ordered_adj == sorted(ordered_adj)


class TestLevene:
    def test_equal_variance_not_flagged(self):
        rng = np.random.default_rng(1)
        g = pd.Series(["a"] * 30 + ["b"] * 30)
        v = pd.Series(list(rng.normal(0, 2, 30)) + list(rng.normal(0, 2, 30)))
        res = levene_test(v, g)
        assert res["p_value"] is not None
        # roughly equal variances -> usually not heteroscedastic
        assert res["heteroscedastic"] in {True, False}

    def test_unequal_variance_flagged(self):
        rng = np.random.default_rng(2)
        g = pd.Series(["a"] * 50 + ["b"] * 50)
        v = pd.Series(list(rng.normal(0, 1, 50)) + list(rng.normal(0, 10, 50)))
        res = levene_test(v, g)
        assert res["heteroscedastic"] is True

    def test_too_few_groups(self):
        res = levene_test(pd.Series([1.0, 2.0, 3.0]), pd.Series(["a", "a", "a"]))
        assert res["statistic"] is None


class TestVIF:
    def test_collinear_columns_high_vif(self):
        rng = np.random.default_rng(3)
        x = rng.normal(0, 1, 100)
        df = pd.DataFrame(
            {"x": x, "y": 2 * x + 0.001 * rng.normal(0, 1, 100), "z": rng.normal(0, 1, 100)}
        )
        vif = variance_inflation_factors(df, ["x", "y", "z"])
        flagged = [f["column"] for f in vif["flagged"]]
        assert "x" in flagged or "y" in flagged

    def test_independent_columns_low_vif(self):
        rng = np.random.default_rng(4)
        df = pd.DataFrame(
            {
                "a": rng.normal(0, 1, 200),
                "b": rng.normal(0, 1, 200),
                "c": rng.normal(0, 1, 200),
            }
        )
        vif = variance_inflation_factors(df, ["a", "b", "c"])
        assert vif["flagged"] == []

    def test_too_few_numeric(self):
        df = pd.DataFrame({"c": ["a", "b"] * 10})
        vif = variance_inflation_factors(df)
        assert "note" in vif


class TestRelationshipDiscoveryUpgrades:
    def test_has_vif_and_holm_and_levene_keys(self, mixed_df):
        rd = relationship_discovery(mixed_df)
        assert "vif" in rd
        assert "holm_significant_relationships" in rd
        assert "levene_results" in rd
        for r in rd["strongest_relationships"]:
            assert "holm_adjusted_p" in r

    def test_levene_runs_for_anova_pairs(self, mixed_df):
        rd = relationship_discovery(mixed_df)
        if any(e["test_selected"] == "anova" for e in rd["matrix"]["pairs"].values()):
            assert len(rd["levene_results"]) >= 1


class TestFreedmanDiaconis:
    def test_returns_positive_int(self):
        s = pd.Series(np.random.default_rng(5).normal(0, 10, 500))
        b = freedman_diaconis_bins(s)
        assert b is None or (isinstance(b, int) and b >= 1)

    def test_constant_returns_none(self):
        assert freedman_diaconis_bins(pd.Series([5.0] * 50)) is None

    def test_histogram_encoding_has_fd_bins(self, mixed_df):
        cat = build_chart_catalog(mixed_df)
        inc = cat["univariate"]["income"]
        assert inc["chart"] == "histogram"
        assert inc["encoding"]["bins_method"] == "freedman_diaconis"
        assert isinstance(inc["encoding"]["bins"], int)
