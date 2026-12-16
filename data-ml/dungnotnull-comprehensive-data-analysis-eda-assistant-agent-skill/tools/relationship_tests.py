"""Correlation, association, and relationship-discovery tests.

Selects the correct test for each pair of variables based on their refined
semantic kind (see :mod:`tools.statistical_engine`) and reports effect sizes
plus significance, per the conventions in ``references/effect-size-conventions.md``.

Implemented (all dependency-light, via scipy/numpy/pandas):

* **Pearson r** -- linear association between two continuous variables, with a
  95% Fisher-z confidence interval.
* **Spearman rho** -- monotonic association (rank-based), robust to outliers
  and non-linear-but-monotonic relationships.
* **Cramer's V** -- corrected association between two categorical variables
  (Bergsma, 2013 bias correction).
* **ANOVA + eta-squared** -- a categorical (>=2 groups) vs continuous
  relationship, with effect size (Cohen, 1988).
* **Point-biserial r** -- binary categorical vs continuous (special case of
  Pearson).
* :func:`relationship_matrix` -- runs the appropriate test for every pair.
* :func:`relationship_discovery` -- assembles a structured report with the
  strongest relationships, multicollinearity flags, and suggested next steps.
"""

from __future__ import annotations

import logging
import math
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from config import StatisticalThresholds, get_settings
from tools.statistical_engine import _safe_float, infer_column_kinds

logger = logging.getLogger(__name__)


def _effect_strength(value: float | None, moderate: float, strong: float) -> str:
    if value is None:
        return "unknown"
    av = abs(value)
    if av >= strong:
        return "strong"
    if av >= moderate:
        return "moderate"
    return "weak"


def pearson_test(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    paired = pd.DataFrame({"x": x, "y": y}).dropna()
    result: dict[str, Any] = {"test": "pearson", "n": int(len(paired))}
    if len(paired) < 3 or paired["x"].std() == 0 or paired["y"].std() == 0:
        result.update(
            {"statistic": None, "p_value": None, "note": "Insufficient variance/samples."}
        )
        return result
    r, p = stats.pearsonr(paired["x"], paired["y"])
    r = _safe_float(r)
    p = _safe_float(p)
    ci = _fisher_z_ci(r, len(paired))
    result.update(
        {
            "statistic": r,
            "p_value": p,
            "confidence_interval_95": ci,
            "effect_size": r,
            "strength": _effect_strength(
                r,
                get_settings().thresholds.correlation_moderate,
                get_settings().thresholds.correlation_strong,
            ),
        }
    )
    return result


def spearman_test(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    paired = pd.DataFrame({"x": x, "y": y}).dropna()
    result: dict[str, Any] = {"test": "spearman", "n": int(len(paired))}
    if len(paired) < 3:
        result.update({"statistic": None, "p_value": None, "note": "Insufficient samples."})
        return result
    rho, p = stats.spearmanr(paired["x"], paired["y"])
    result.update(
        {
            "statistic": _safe_float(rho),
            "p_value": _safe_float(p),
            "effect_size": _safe_float(rho),
            "strength": _effect_strength(
                _safe_float(rho),
                get_settings().thresholds.correlation_moderate,
                get_settings().thresholds.correlation_strong,
            ),
        }
    )
    return result


def _fisher_z_ci(r: float | None, n: int) -> list[float | None] | None:
    if r is None or abs(r) >= 1 or n < 4:
        return None
    z = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3)
    zcrit = 1.959963984540054
    low = math.tanh(z - zcrit * se)
    high = math.tanh(z + zcrit * se)
    return [_safe_float(low), _safe_float(high)]


def cramers_v(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    """Corrected Cramer's V (Bergsma, 2013) for two categorical variables."""
    paired = pd.DataFrame({"x": x, "y": y}).dropna()
    result: dict[str, Any] = {"test": "cramers_v", "n": int(len(paired))}
    if len(paired) < 2:
        result.update({"statistic": None, "p_value": None, "note": "Insufficient samples."})
        return result
    table = pd.crosstab(paired["x"], paired["y"])
    if table.shape[0] < 2 or table.shape[1] < 2:
        result.update({"statistic": 0.0, "p_value": 1.0, "note": "A variable is constant."})
        return result
    chi2, p, dof, _ = stats.chi2_contingency(table, correction=False)
    n = float(table.to_numpy().sum())
    r, k = table.shape
    # Bias-corrected Cramer's V (Bergsma).
    phi2 = max(0.0, chi2 / n - ((k - 1) * (r - 1)) / (n - 1))
    r_corr = r - ((r - 1) ** 2) / (n - 1)
    k_corr = k - ((k - 1) ** 2) / (n - 1)
    denom = math.sqrt(max(1e-12, (k_corr - 1) * (r_corr - 1)))
    v = math.sqrt(phi2 / denom) if denom > 0 else 0.0
    v = max(0.0, min(1.0, v))
    result.update(
        {
            "statistic": _safe_float(v),
            "chi2": _safe_float(chi2),
            "dof": int(dof),
            "p_value": _safe_float(p),
            "effect_size": _safe_float(v),
            "strength": _effect_strength(v, 0.3, 0.5),
        }
    )
    return result


def anova_test(numeric: pd.Series, categorical: pd.Series) -> dict[str, Any]:
    """One-way ANOVA + eta-squared for categorical (>=2 groups) vs numeric."""
    paired = pd.DataFrame(
        {"value": pd.to_numeric(numeric, errors="coerce"), "group": categorical}
    ).dropna()
    result: dict[str, Any] = {"test": "anova", "n": int(len(paired))}
    groups = [
        g["value"].to_numpy() for _, g in paired.groupby("group", observed=True) if len(g) > 0
    ]
    groups = [g for g in groups if len(g) > 0]
    n_groups = len(groups)
    if n_groups < 2 or len(paired) < 3:
        result.update(
            {"statistic": None, "p_value": None, "note": "Need >=2 groups and >=3 samples."}
        )
        return result
    if all(np.std(g, ddof=1) == 0 for g in groups if len(g) > 1):
        result.update({"statistic": None, "p_value": None, "note": "Zero within-group variance."})
        return result
    try:
        f, p = stats.f_oneway(*groups)
    except Exception:  # noqa: BLE001
        result.update({"statistic": None, "p_value": None, "note": "ANOVA failed."})
        return result
    # Eta-squared effect size.
    grand_mean = float(paired["value"].mean())
    ss_between = float(sum(len(g) * (float(np.mean(g)) - grand_mean) ** 2 for g in groups))
    ss_total = float(((paired["value"] - grand_mean) ** 2).sum())
    eta2 = ss_between / ss_total if ss_total > 0 else 0.0
    result.update(
        {
            "statistic": _safe_float(f),
            "p_value": _safe_float(p),
            "dof_between": n_groups - 1,
            "dof_within": int(len(paired) - n_groups),
            "effect_size": _safe_float(eta2),
            "effect_size_name": "eta_squared",
            "n_groups": n_groups,
            "strength": _effect_strength(eta2, 0.06, 0.14),
        }
    )
    return result


def point_biserial_test(binary: pd.Series, numeric: pd.Series) -> dict[str, Any]:
    """Point-biserial correlation for binary categorical vs continuous."""
    paired = pd.DataFrame(
        {"b": pd.Categorical(binary).codes, "v": pd.to_numeric(numeric, errors="coerce")}
    ).dropna()
    paired = paired[paired["b"].isin([0, 1])]
    result: dict[str, Any] = {"test": "point_biserial", "n": int(len(paired))}
    if paired["b"].nunique() < 2 or len(paired) < 3 or paired["v"].std() == 0:
        result.update({"statistic": None, "p_value": None, "note": "Insufficient variance/groups."})
        return result
    r, p = stats.pointbiserialr(paired["b"], paired["v"])
    r = _safe_float(r)
    result.update(
        {
            "statistic": r,
            "p_value": _safe_float(p),
            "effect_size": r,
            "strength": _effect_strength(
                r,
                get_settings().thresholds.correlation_moderate,
                get_settings().thresholds.correlation_strong,
            ),
        }
    )
    return result


def holm_bonferroni(p_values: list[float | None], alpha: float) -> list[dict[str, Any]]:
    """Holm (1979) step-down multiple-comparison correction.

    Returns one entry per input p-value (in original order) with the adjusted
    p-value and a ``reject`` flag. Uniformly more powerful than Bonferroni while
    still controlling the family-wise error rate.
    """
    indexed = [(i, pv) for i, pv in enumerate(p_values) if pv is not None]
    m = len(indexed)
    results: list[dict[str, Any]] = [
        {"raw_p": pv, "adjusted_p": None, "reject": False} for pv in p_values
    ]
    if m == 0:
        return results
    ranked = sorted(indexed, key=lambda t: t[1])
    running_max = 0.0
    for rank, (orig_i, pv) in enumerate(ranked):
        adj = min(1.0, (m - rank) * pv)
        running_max = max(running_max, adj)  # enforce monotonicity
        results[orig_i] = {
            "raw_p": pv,
            "adjusted_p": round(running_max, 6),
            "reject": running_max <= alpha,
        }
    return results


def levene_test(numeric: pd.Series, categorical: pd.Series) -> dict[str, Any]:
    """Levene (1960) / Brown-Forsythe (1974) equal-variance test.

    Uses the median variant (Brown-Forsythe) for robustness. Run alongside ANOVA
    to detect heteroscedasticity that violates ANOVA's equal-variance assumption.
    """
    paired = pd.DataFrame(
        {"value": pd.to_numeric(numeric, errors="coerce"), "group": categorical}
    ).dropna()
    result: dict[str, Any] = {"test": "levene_brown_forsythe", "n": int(len(paired))}
    groups = [
        g["value"].to_numpy() for _, g in paired.groupby("group", observed=True) if len(g) > 0
    ]
    groups = [g for g in groups if len(g) > 1]
    if len(groups) < 2:
        result.update(
            {"statistic": None, "p_value": None, "note": "Need >=2 groups with >1 value."}
        )
        return result
    try:
        w, p_val = stats.levene(*groups, center="median")
    except Exception:  # noqa: BLE001
        result.update({"statistic": None, "p_value": None, "note": "Levene test failed."})
        return result
    result.update(
        {
            "statistic": _safe_float(w),
            "p_value": _safe_float(p_val),
            "heteroscedastic": bool(p_val < 0.05),
        }
    )
    return result


def variance_inflation_factors(
    df: pd.DataFrame, numeric_cols: list[str] | None = None
) -> dict[str, Any]:
    """Per-column Variance Inflation Factor (Marquardt 1970; O'Brien 2007).

    VIF_j = 1 / (1 - R_j^2), where R_j^2 is from regressing column j on the
    other numeric columns. VIF >= 5 flags moderate, >= 10 severe
    multicollinearity. Constant or perfectly collinear columns return
    ``inf``/``None`` with a note.
    """
    if numeric_cols is None:
        from tools.statistical_engine import infer_column_kinds

        profiles = infer_column_kinds(df)
        numeric_cols = [
            c for c, pr in profiles.items() if pr.kind in {"numeric_continuous", "numeric_discrete"}
        ]
    numeric_cols = [c for c in numeric_cols if c in df.columns]
    result: dict[str, Any] = {"columns": {}, "flagged": []}
    if len(numeric_cols) < 2:
        result["note"] = "VIF requires >=2 numeric columns."
        return result
    mat = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
    mat = mat.dropna()
    if len(mat) < 3:
        result["note"] = "VIF requires >=3 complete rows."
        return result
    for j, col in enumerate(numeric_cols):
        y = mat[col].to_numpy()
        others = [numeric_cols[k] for k in range(len(numeric_cols)) if k != j]
        x_mat = mat[others].to_numpy()
        if x_mat.shape[1] == 0:
            continue
        x_mat = np.column_stack([np.ones(len(x_mat)), x_mat])
        try:
            beta, *_ = np.linalg.lstsq(x_mat, y, rcond=None)
            resid = y - x_mat @ beta
            ss_res = float(np.sum(resid**2))
            ss_tot = float(np.sum((y - y.mean()) ** 2))
            r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
        except Exception:  # noqa: BLE001
            result["columns"][col] = {"vif": None, "r_squared": None, "severity": "unknown"}
            continue
        if r2 >= 1.0:
            vif = float("inf")
            severity = "severe"
        else:
            vif = 1.0 / (1.0 - r2)
            severity = "severe" if vif >= 10 else ("moderate" if vif >= 5 else "ok")
        result["columns"][col] = {
            "vif": _safe_float(vif),
            "r_squared": _safe_float(r2),
            "severity": severity,
        }
        if severity != "ok":
            result["flagged"].append({"column": col, "vif": _safe_float(vif), "severity": severity})
    result["flagged"].sort(key=lambda f: (f["vif"] is None, -(f["vif"] or 0)))
    return result


def select_relationship_test(kind_a: str, kind_b: str) -> str:
    """Select the appropriate test for a pair of column kinds."""
    a, b = sorted([kind_a, kind_b])
    numeric = {"numeric_continuous", "numeric_discrete"}
    categorical = {"categorical_nominal", "categorical_ordinal"}
    if a in numeric and b in numeric:
        return "pearson"
    if a == "boolean" and b in numeric:
        return "point_biserial"
    if a in categorical and b == "boolean":
        return "cramers_v"
    if a in categorical and b in categorical:
        return "cramers_v"
    if a in categorical and b in numeric:
        return "anova"
    return "none"


def relationship_matrix(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Run the appropriate association test for every pair of columns."""
    thresholds = thresholds or get_settings().thresholds
    profiles = infer_column_kinds(df, thresholds)
    numeric = {
        c for c, p in profiles.items() if p.kind in {"numeric_continuous", "numeric_discrete"}
    }
    categorical = {
        c for c, p in profiles.items() if p.kind in {"categorical_nominal", "categorical_ordinal"}
    }
    boolean = {c for c, p in profiles.items() if p.kind == "boolean"}

    cols = list(profiles)
    pairs: dict[str, dict[str, Any]] = {}
    for i, a in enumerate(cols):
        for b in cols[i + 1 :]:
            ka = profiles[a].kind
            kb = profiles[b].kind
            test_name = select_relationship_test(ka, kb)
            key = f"{a}|{b}"
            entry: dict[str, Any] = {"test_selected": test_name, "kind_a": ka, "kind_b": kb}
            try:
                if test_name == "pearson":
                    entry["result"] = pearson_test(df[a], df[b])
                elif test_name == "spearman":
                    entry["result"] = spearman_test(df[a], df[b])
                elif test_name == "cramers_v":
                    entry["result"] = cramers_v(df[a], df[b])
                elif test_name == "anova":
                    # numeric vs categorical
                    if a in numeric:
                        entry["result"] = anova_test(df[a], df[b])
                    else:
                        entry["result"] = anova_test(df[b], df[a])
                elif test_name == "point_biserial":
                    if a in boolean:
                        entry["result"] = point_biserial_test(df[a], df[b])
                    else:
                        entry["result"] = point_biserial_test(df[b], df[a])
                else:
                    entry["result"] = {"note": "No applicable relationship test for these kinds."}
            except Exception as exc:  # noqa: BLE001
                logger.exception("Relationship test failed for %s", key)
                entry["result"] = {"error": str(exc)}
            pairs[key] = entry
    return {
        "pairs": pairs,
        "numeric_columns": sorted(numeric),
        "categorical_columns": sorted(categorical | boolean),
    }


def relationship_discovery(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Assemble a structured relationship report with strongest associations.

    Extends pairwise tests with three paper-grounded upgrades:
    * **VIF** (Marquardt 1970; O'Brien 2007) quantitative multicollinearity.
    * **Holm-Bonferroni** (Holm 1979) multiple-comparison correction.
    * **Levene/Brown-Forsythe** (1960/1974) equal-variance checks with ANOVA.
    """
    thresholds = thresholds or get_settings().thresholds
    matrix = relationship_matrix(df, thresholds)
    ranked: list[dict[str, Any]] = []
    levene_results: list[dict[str, Any]] = []
    for key, entry in matrix["pairs"].items():
        res = entry.get("result", {})
        es = res.get("effect_size")
        if es is None:
            continue
        ranked.append(
            {
                "pair": key,
                "test": entry["test_selected"],
                "effect_size": es,
                "abs_effect_size": abs(es),
                "p_value": res.get("p_value"),
                "strength": res.get("strength"),
            }
        )
        if entry["test_selected"] == "anova":
            cols = key.split("|")
            cat = cols[0] if cols[0] not in matrix["numeric_columns"] else cols[1]
            num = cols[1] if cols[0] not in matrix["numeric_columns"] else cols[0]
            lev = levene_test(df[num], df[cat])
            lev["pair"] = key
            levene_results.append(lev)
    ranked.sort(key=lambda r: r["abs_effect_size"], reverse=True)

    # Holm-Bonferroni correction over all pairwise p-values.
    p_values = [r["p_value"] for r in ranked]
    holm = holm_bonferroni(p_values, thresholds.significance_alpha)
    for r, h in zip(ranked, holm, strict=True):
        r["holm_adjusted_p"] = h["adjusted_p"]
        r["reject_holm"] = h["reject"]

    # Multicollinearity heuristic among numeric pairs (|r| >= strong threshold).
    multicollinear = [
        r
        for r in ranked
        if r["test"] in {"pearson", "spearman", "point_biserial"}
        and r["abs_effect_size"] >= thresholds.correlation_strong
    ]

    significant = [
        r
        for r in ranked
        if r["p_value"] is not None and r["p_value"] < thresholds.significance_alpha
    ]
    significant_holm = [r for r in ranked if r.get("reject_holm")]

    vif = variance_inflation_factors(df, matrix["numeric_columns"])

    return {
        "matrix": matrix,
        "strongest_relationships": ranked[:10],
        "significant_relationships": significant[:20],
        "holm_significant_relationships": significant_holm[:20],
        "multicollinearity_flags": multicollinear[:10],
        "vif": vif,
        "levene_results": levene_results,
        "next_steps": _relationship_next_steps(ranked, vif, thresholds),
    }


def _relationship_next_steps(
    ranked: list[dict[str, Any]],
    vif: dict[str, Any],
    thresholds: StatisticalThresholds,
) -> list[str]:
    steps: list[str] = []
    if not ranked:
        steps.append(
            "No measurable pairwise relationships; consider feature "
            "engineering or nonlinear methods."
        )
        return steps
    strong = [r for r in ranked if r["strength"] == "strong"]
    if strong:
        steps.append(
            "Strong relationships detected; verify direction and check for leakage before modeling."
        )
    if any(
        r["test"] in {"pearson", "spearman"}
        and r["abs_effect_size"] >= thresholds.correlation_strong
        for r in ranked
    ):
        steps.append(
            "Multicollinearity risk among strong numeric pairs; consider "
            "dropping or combining correlated features."
        )
    vif_flagged = vif.get("flagged", []) if isinstance(vif, dict) else []
    if vif_flagged:
        cols = ", ".join(f["column"] for f in vif_flagged[:3])
        steps.append(
            f"VIF flags quantitative multicollinearity for: {cols} "
            "(VIF>=5 moderate, >=10 severe); consider dropping or PCA."
        )
    if any(r["test"] in {"cramers_v", "anova"} for r in ranked):
        steps.append(
            "Categorical associations present; encode carefully and watch rare-category leakage."
        )
    steps.append(
        "Validate discovered relationships on a held-out sample before trusting them for modeling."
    )
    return steps


__all__ = [
    "anova_test",
    "cramers_v",
    "holm_bonferroni",
    "levene_test",
    "pearson_test",
    "point_biserial_test",
    "relationship_discovery",
    "relationship_matrix",
    "select_relationship_test",
    "spearman_test",
    "variance_inflation_factors",
]
