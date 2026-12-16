"""Missing-data diagnostics implementing Rubin's MCAR/MAR/MNAR taxonomy.

References
----------
* Rubin, D. B. (1976). *Inference and Missing Data*. Biometrika 63(3).
* Little, R. J. A. (1988). *A Test of Missing Completely at Random for
  Multivariate Data with Missing Values*. JASA 83(404).

The module provides deterministic, dependency-light diagnostics:

* :func:`missingness_summary` -- per-column missing counts/rates.
* :func:`missingness_correlation` -- pairwise correlation of missingness
  indicators (reveals co-missingness patterns).
* :func:`little_mcar_test` -- the standard Little's MCAR test over the
  numeric columns, returning a chi-square statistic, degrees of freedom, and
  p-value.
* :func:`classify_missingness_mechanism` -- a per-column MCAR/MAR/MNAR
  heuristic using association tests between each column's missingness
  indicator and the *observed* values of other columns, with a Bonferroni
  correction. MNAR is never confirmed from data alone and is always flagged
  as a non-excludable caveat requiring domain knowledge.
* :func:`missing_data_report` -- assembles all of the above into one
  structured, JSON-serializable report.

All routines degrade gracefully on tiny or fully-observed datasets and never
raise on missing inputs; they surface notes instead.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Mapping
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from config import StatisticalThresholds, get_settings
from tools.statistical_engine import (
    _safe_float,
    infer_column_kinds,
)

logger = logging.getLogger(__name__)


def missingness_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Per-column and dataset-level missingness summary."""
    n_rows = int(len(df))
    per_column: dict[str, Any] = {}
    for col in df.columns:
        missing = int(df[col].isna().sum())
        per_column[str(col)] = {
            "missing": missing,
            "missing_pct": _safe_float(missing / n_rows) if n_rows else None,
            "complete": int(df[col].notna().sum()),
        }
    total_cells = int(df.size)
    total_missing = int(df.isna().sum().sum())
    return {
        "n_rows": n_rows,
        "total_cells": total_cells,
        "total_missing": total_missing,
        "overall_missing_pct": _safe_float(total_missing / total_cells) if total_cells else None,
        "columns_with_missing": [c for c, v in per_column.items() if v["missing"] > 0],
        "per_column": per_column,
    }


def missingness_indicator_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Boolean DataFrame where True indicates a missing cell."""
    return df.isna()


def missingness_correlation(df: pd.DataFrame) -> dict[str, Any]:
    """Pairwise phi correlation among missingness indicators.

    Only columns with at least one missing value are considered. High absolute
    correlation indicates co-missingness (e.g., two fields collected together).
    """
    missing_cols = [c for c in df.columns if df[c].isna().any()]
    if len(missing_cols) < 2:
        return {
            "matrix": {},
            "strong_pairs": [],
            "note": "Fewer than two columns with missingness; no correlations.",
        }
    indicators = df[missing_cols].isna().astype(int)
    corr = indicators.corr(method="pearson")
    matrix: dict[str, dict[str, Any]] = {}
    strong_pairs: list[dict[str, Any]] = []
    for i, a in enumerate(missing_cols):
        for b in missing_cols[i + 1 :]:
            val = _safe_float(corr.loc[a, b])
            if val is None:
                continue
            matrix.setdefault(str(a), {})[str(b)] = val
            if abs(val) >= 0.5:
                strong_pairs.append(
                    {"column_a": str(a), "column_b": str(b), "phi": val, "abs": abs(val)}
                )
    strong_pairs.sort(key=lambda p: p["abs"], reverse=True)
    return {"matrix": matrix, "strong_pairs": strong_pairs}


def little_mcar_test(
    df: pd.DataFrame,
    thresholds: StatisticalThresholds | None = None,
) -> dict[str, Any]:
    """Little's MCAR test over the numeric columns of ``df``.

    Returns the chi-square statistic, degrees of freedom, and p-value. The
    null hypothesis is that data are MCAR; a small p-value rejects MCAR (data
    are MAR or MNAR). Uses a Moore-Penrose pseudo-inverse for numerical
    stability and a small ridge for singular covariance matrices.
    """
    thresholds = thresholds or get_settings().thresholds
    numeric_df = df.select_dtypes(include=[np.number])
    numeric_cols = list(numeric_df.columns)
    if numeric_df.empty or len(df) == 0:
        return {
            "test": "little_mcar",
            "statistic": None,
            "dof": 0,
            "p_value": None,
            "decision": "not_applicable",
            "note": "No numeric columns or empty dataset; Little's test not applicable.",
        }

    # Drop rows that are entirely missing across numeric columns.
    numeric_df = numeric_df.dropna(how="all")
    if len(numeric_df) == 0:
        return {
            "test": "little_mcar",
            "statistic": None,
            "dof": 0,
            "p_value": None,
            "decision": "not_applicable",
            "note": "All numeric rows fully missing.",
        }

    any_missing = numeric_df.isna().any().any()
    if not any_missing:
        return {
            "test": "little_mcar",
            "statistic": 0.0,
            "dof": 0,
            "p_value": 1.0,
            "decision": "fail_to_reject_mcar",
            "note": "No missingness in numeric columns; MCAR not rejected.",
        }

    overall_mean = numeric_df.mean(axis=0, skipna=True)
    cov = numeric_df.cov()
    # Ridge-regularize for invertibility with tiny / collinear datasets.
    ridge = 1e-8 * float(np.trace(cov.values) / max(1, len(cov)))
    cov_reg = cov + pd.DataFrame(np.eye(len(cov)) * ridge, index=cov.index, columns=cov.columns)

    # Group rows by missingness pattern (over numeric columns only).
    patterns = numeric_df.isna().astype(int)
    pattern_groups = patterns.groupby(list(patterns.columns)).groups

    stat = 0.0
    dof = 0
    p = len(numeric_cols)
    for pattern_key, idx in pattern_groups.items():
        # pattern_key is a tuple of 0/1 per numeric column; 1 = missing.
        observed_mask = [not bool(m) for m in pattern_key]
        observed_cols = [c for c, ok in zip(numeric_cols, observed_mask, strict=False) if ok]
        n_g = len(idx)
        if not observed_cols or n_g == 0:
            continue
        group = numeric_df.iloc[idx][observed_cols]
        if group.dropna(how="all").empty:
            continue
        diff = (group.mean(axis=0, skipna=True) - overall_mean[observed_cols]).to_numpy()
        sub_cov = cov_reg.loc[observed_cols, observed_cols].to_numpy()
        try:
            inv = np.linalg.pinv(sub_cov)
        except np.linalg.LinAlgError:
            continue
        contribution = float(n_g * diff @ inv @ diff)
        if math.isfinite(contribution):
            stat += contribution
        dof += len(observed_cols)
    dof = max(0, dof - p)

    if dof <= 0:
        return {
            "test": "little_mcar",
            "statistic": _safe_float(stat),
            "dof": 0,
            "p_value": None,
            "decision": "inconclusive",
            "note": "Insufficient degrees of freedom to evaluate Little's test.",
        }
    p_value = float(stats.chi2.sf(stat, dof))
    decision = "reject_mcar" if p_value < thresholds.significance_alpha else "fail_to_reject_mcar"
    return {
        "test": "little_mcar",
        "statistic": _safe_float(stat),
        "dof": int(dof),
        "p_value": _safe_float(p_value),
        "alpha": thresholds.significance_alpha,
        "decision": decision,
    }


def classify_missingness_mechanism(
    df: pd.DataFrame,
    thresholds: StatisticalThresholds | None = None,
) -> dict[str, dict[str, Any]]:
    """Per-column MCAR/MAR/MNAR heuristic.

    For each column with missingness, test whether its missingness indicator
    is associated with the *observed* values of every other column (point
    biserial for numeric, chi-square for categorical), with a Bonferroni
    correction over the number of tests. Significant association with observed
    variables supports MAR. MNAR cannot be detected from observed data and is
    always flagged as a non-excludable caveat.
    """
    thresholds = thresholds or get_settings().thresholds
    profiles = infer_column_kinds(df, thresholds)
    numeric_cols = [
        c for c, p in profiles.items() if p.kind in {"numeric_continuous", "numeric_discrete"}
    ]
    categorical_cols = [
        c
        for c, p in profiles.items()
        if p.kind in {"categorical_nominal", "categorical_ordinal", "boolean"}
    ]
    missing_cols = [c for c in df.columns if df[c].isna().any()]

    classifications: dict[str, dict[str, Any]] = {}
    for col in missing_cols:
        indicator = df[col].isna().astype(int)
        n_missing = int(indicator.sum())
        n_observed = int((1 - indicator).sum())
        evidence: list[dict[str, Any]] = []

        candidate_tests = len(numeric_cols) + len(categorical_cols) - 1
        corrected_alpha = (
            thresholds.significance_alpha / max(1, candidate_tests)
            if candidate_tests > 0
            else thresholds.significance_alpha
        )
        significant = False

        for other in numeric_cols:
            if other == col:
                continue
            paired = pd.DataFrame({"m": indicator, "v": df[other]}).dropna(subset=["v"])
            if paired.empty:
                continue
            try:
                r, p_val = stats.pointbiserialr(paired["m"], paired["v"])
            except Exception:  # noqa: BLE001 - constant/edge inputs
                continue
            r = _safe_float(r)
            p_val = _safe_float(p_val)
            if p_val is not None and p_val < corrected_alpha:
                significant = True
                evidence.append(
                    {
                        "associated_with": str(other),
                        "test": "point_biserial",
                        "statistic": r,
                        "p_value": p_val,
                        "corrected_alpha": corrected_alpha,
                    }
                )

        for other in categorical_cols:
            if other == col:
                continue
            paired = pd.DataFrame({"m": indicator, "v": df[other]}).dropna()
            if paired.empty:
                continue
            try:
                table = pd.crosstab(paired["m"], paired["v"])
                if table.shape[0] < 2 or table.shape[1] < 2:
                    continue
                chi2, p_val, _, _ = stats.chi2_contingency(table)
            except Exception:  # noqa: BLE001
                continue
            p_val = _safe_float(p_val)
            if p_val is not None and p_val < corrected_alpha:
                significant = True
                evidence.append(
                    {
                        "associated_with": str(other),
                        "test": "chi_square",
                        "statistic": _safe_float(chi2),
                        "p_value": p_val,
                        "corrected_alpha": corrected_alpha,
                    }
                )

        if significant:
            mechanism = "MAR"
            rationale = (
                "Missingness in this column is associated with observed values of "
                "other variables (Bonferroni-corrected tests); consistent with MAR."
            )
        else:
            mechanism = "MCAR"
            rationale = (
                "No significant association between this column's missingness and "
                "observed values of other variables; MCAR not contradicted."
            )

        classifications[str(col)] = {
            "mechanism": mechanism,
            "missing": n_missing,
            "observed": n_observed,
            "missing_pct": _safe_float(n_missing / len(df)) if len(df) else None,
            "corrected_alpha": corrected_alpha,
            "evidence": evidence,
            "rationale": rationale,
            "mnar_caveat": (
                "MNAR cannot be excluded from observed data alone; confirm with "
                "domain knowledge or a sensitivity analysis."
            ),
        }
    return classifications


def missing_data_report(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Assemble the full missing-data diagnostics report."""
    thresholds = thresholds or get_settings().thresholds
    summary = missingness_summary(df)
    correlation = missingness_correlation(df)
    little = little_mcar_test(df, thresholds)
    mechanisms = classify_missingness_mechanism(df, thresholds)

    high_missing = [
        c
        for c, v in summary["per_column"].items()
        if (v["missing_pct"] or 0) >= thresholds.missing_high_rate_threshold
    ]
    return {
        "summary": summary,
        "missingness_correlation": correlation,
        "little_mcar_test": little,
        "mechanism_classification": mechanisms,
        "high_missing_columns": high_missing,
        "recommendation": _missing_recommendation(summary, little, mechanisms),
    }


def _missing_recommendation(
    summary: Mapping[str, Any],
    little: Mapping[str, Any],
    mechanisms: Mapping[str, Mapping[str, Any]],
) -> list[str]:
    recs: list[str] = []
    if summary.get("overall_missing_pct", 0) == 0:
        recs.append("No missingness detected; no imputation required.")
        return recs
    if little.get("decision") == "reject_mcar":
        recs.append(
            "Little's MCAR test rejects MCAR; prefer MAR-aware methods (multiple "
            "imputation) over complete-case analysis."
        )
    elif little.get("decision") == "fail_to_reject_mcar":
        recs.append(
            "Little's MCAR test does not reject MCAR; complete-case analysis "
            "may be acceptable if missingness is low."
        )
    mar_cols = [c for c, m in mechanisms.items() if m["mechanism"] == "MAR"]
    if mar_cols:
        recs.append(
            f"Columns with MAR evidence: {', '.join(mar_cols)}. Use their observed "
            "predictors for imputation."
        )
    recs.append(
        "Always consider MNAR via domain knowledge; run a sensitivity "
        "analysis when missingness is substantive."
    )
    return recs


__all__ = [
    "classify_missingness_mechanism",
    "little_mcar_test",
    "missing_data_report",
    "missingness_correlation",
    "missingness_indicator_matrix",
    "missingness_summary",
]
