"""Outlier detection: IQR, modified Z-score (MAD), and Isolation Forest.

Each method is implemented as a standalone, fully-tested function returning
plain JSON-serializable results, and :func:`detect_outliers` runs all three
and reconciles them into a per-column summary with agreement counts.

Methods
-------
* **IQR (Tukey)** -- flag values outside ``[Q1 - k*IQR, Q3 + k*IQR]`` with
  ``k`` configurable (default 1.5). The canonical EDA rule from Tukey (1977).
* **Modified Z-score (MAD)** -- flag values whose
  ``0.6745 * (x - median) / MAD`` exceeds a threshold (default 3.5), robust to
  the masking effect that breaks the classic Z-score (Rousseeuw & Croux).
* **Isolation Forest (Liu, Ting & Zhou, 2008)** -- a model-based anomaly
  detector via scikit-learn, gated by the ``enable_isolation_forest`` feature
  flag so it can be turned off in constrained environments.

Edge cases (non-numeric, constant, all-missing, single-value columns) are
handled explicitly.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from config import Settings, StatisticalThresholds, get_settings
from tools.statistical_engine import _safe_float, infer_column_kinds

logger = logging.getLogger(__name__)

DEFAULT_MAD_THRESHOLD = 3.5
MAD_CONSTANT = 0.6745


def _numeric_columns(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> list[str]:
    thresholds = thresholds or get_settings().thresholds
    profiles = infer_column_kinds(df, thresholds)
    return [c for c, p in profiles.items() if p.kind in {"numeric_continuous", "numeric_discrete"}]


def iqr_outliers(series: pd.Series, multiplier: float | None = None) -> dict[str, Any]:
    """Tukey IQR outlier detection for a single numeric series."""
    thresholds = get_settings().thresholds
    multiplier = multiplier if multiplier is not None else thresholds.iqr_multiplier
    valid = series.dropna().astype(float)
    n_total = int(len(series))
    result: dict[str, Any] = {
        "method": "iqr",
        "multiplier": multiplier,
        "n_total": n_total,
        "n_valid": int(len(valid)),
    }
    if len(valid) < 4:
        result.update({"n_outliers": 0, "outlier_pct": None, "bounds": None, "outlier_indices": []})
        result["note"] = "Fewer than 4 valid values; IQR not meaningful."
        return result

    q1 = float(np.quantile(valid, 0.25))
    q3 = float(np.quantile(valid, 0.75))
    iqr = q3 - q1
    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    mask = (series.astype(float) < lower) | (series.astype(float) > upper)
    mask = mask & series.notna()
    indices = [int(i) for i in series.index[mask].tolist()] if mask.any() else []
    result.update(
        {
            "q1": _safe_float(q1),
            "q3": _safe_float(q3),
            "iqr": _safe_float(iqr),
            "lower_bound": _safe_float(lower),
            "upper_bound": _safe_float(upper),
            "n_outliers": int(mask.sum()),
            "outlier_pct": _safe_float(mask.sum() / series.notna().sum()),
            "outlier_indices": indices,
        }
    )
    return result


def modified_zscore_outliers(series: pd.Series, threshold: float | None = None) -> dict[str, Any]:
    """Modified Z-score outlier detection using median absolute deviation.

    Robust to masking; preferred over the classic mean/std Z-score for skewed
    or heavy-tailed distributions (Iglewicz & Hoaglin, 1993).
    """
    threshold = threshold if threshold is not None else DEFAULT_MAD_THRESHOLD
    valid = series.dropna().astype(float)
    result: dict[str, Any] = {
        "method": "modified_zscore",
        "threshold": threshold,
        "n_total": int(len(series)),
        "n_valid": int(len(valid)),
    }
    if len(valid) < 4:
        result.update({"n_outliers": 0, "outlier_pct": None, "outlier_indices": []})
        result["note"] = "Fewer than 4 valid values; modified Z-score not meaningful."
        return result

    median = float(np.median(valid))
    mad = float(np.median(np.abs(valid - median)))
    result["median"] = _safe_float(median)
    result["mad"] = _safe_float(mad)
    if mad == 0:
        # Fall back to mean absolute deviation if MAD is zero.
        meanad = float(np.mean(np.abs(valid - median)))
        result["mad_zero"] = True
        if meanad == 0:
            result.update(
                {
                    "n_outliers": 0,
                    "outlier_pct": 0.0,
                    "outlier_indices": [],
                    "note": "Constant column; no outliers detectable.",
                }
            )
            return result
        scores = MAD_CONSTANT * (series.astype(float) - median) / meanad
    else:
        scores = MAD_CONSTANT * (series.astype(float) - median) / mad

    mask = (scores.abs() > threshold) & series.notna()
    indices = [int(i) for i in series.index[mask].tolist()] if mask.any() else []
    result.update(
        {
            "n_outliers": int(mask.sum()),
            "outlier_pct": _safe_float(mask.sum() / series.notna().sum()),
            "outlier_indices": indices,
        }
    )
    return result


def zscore_outliers(series: pd.Series, threshold: float | None = None) -> dict[str, Any]:
    """Classic Z-score detection (mean/std). Included for completeness and
    comparison; less robust than :func:`modified_zscore_outliers`."""
    thresholds = get_settings().thresholds
    threshold = threshold if threshold is not None else thresholds.zscore_threshold
    valid = series.dropna().astype(float)
    result: dict[str, Any] = {
        "method": "zscore",
        "threshold": threshold,
        "n_total": int(len(series)),
        "n_valid": int(len(valid)),
    }
    if len(valid) < 3:
        result.update({"n_outliers": 0, "outlier_pct": None, "outlier_indices": []})
        result["note"] = "Fewer than 3 valid values; Z-score not meaningful."
        return result

    mean = float(np.mean(valid))
    std = float(np.std(valid, ddof=1))
    result["mean"] = _safe_float(mean)
    result["std"] = _safe_float(std)
    if std == 0:
        result.update(
            {
                "n_outliers": 0,
                "outlier_pct": 0.0,
                "outlier_indices": [],
                "note": "Zero variance; no outliers detectable.",
            }
        )
        return result
    scores = (series.astype(float) - mean) / std
    mask = (scores.abs() > threshold) & series.notna()
    indices = [int(i) for i in series.index[mask].tolist()] if mask.any() else []
    result.update(
        {
            "n_outliers": int(mask.sum()),
            "outlier_pct": _safe_float(mask.sum() / series.notna().sum()),
            "outlier_indices": indices,
        }
    )
    return result


def isolation_forest_outliers(
    df: pd.DataFrame,
    thresholds: StatisticalThresholds | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Isolation Forest anomaly detection across all numeric columns jointly.

    Returns a per-column summary plus the global anomaly indices. Requires at
    least two numeric columns and enough rows to fit; otherwise reports not
    applicable. Honors the ``enable_isolation_forest`` feature flag.
    """
    settings = settings or get_settings()
    thresholds = thresholds or settings.thresholds
    result: dict[str, Any] = {
        "method": "isolation_forest",
        "contamination": thresholds.isolation_forest_contamination,
        "random_state": thresholds.isolation_forest_random_state,
        "enabled": bool(settings.flags.enable_isolation_forest),
    }
    if not settings.flags.enable_isolation_forest:
        result.update(
            {
                "n_anomalies": 0,
                "anomaly_indices": [],
                "per_column": {},
                "note": "Isolation Forest disabled via feature flag.",
            }
        )
        return result

    numeric_cols = _numeric_columns(df, thresholds)
    numeric_df = (
        df[numeric_cols].apply(pd.to_numeric, errors="coerce") if numeric_cols else pd.DataFrame()
    )
    if numeric_df.empty or numeric_df.shape[1] < 2 or numeric_df.shape[0] < 8:
        result.update(
            {
                "n_anomalies": 0,
                "anomaly_indices": [],
                "per_column": {},
                "note": "Isolation Forest requires >=2 numeric columns and >=8 rows.",
            }
        )
        return result

    # Impute with column median for fitting only; anomalies are scored on rows
    # that were mostly observed.
    imputed = numeric_df.fillna(numeric_df.median())
    if imputed.isna().any().any():
        imputed = imputed.fillna(0.0)
    try:
        model = IsolationForest(
            contamination=thresholds.isolation_forest_contamination,
            random_state=thresholds.isolation_forest_random_state,
            n_estimators=100,
        )
        preds = model.fit_predict(imputed)
    except Exception as exc:  # noqa: BLE001 - defensive
        logger.exception("Isolation Forest failed: %s", exc)
        result.update(
            {
                "n_anomalies": 0,
                "anomaly_indices": [],
                "per_column": {},
                "error": str(exc),
                "note": "Isolation Forest failed to fit.",
            }
        )
        return result

    anomaly_mask = preds == -1
    anomaly_idx = [int(i) for i in df.index[anomaly_mask].tolist()]
    per_column: dict[str, Any] = {}
    for col in numeric_cols:
        col_values = numeric_df[col]
        anomaly_values = col_values.loc[df.index[anomaly_mask]]
        per_column[col] = {
            "anomaly_count_in_column": int(anomaly_values.notna().sum()),
            "anomaly_min": _safe_float(anomaly_values.min()),
            "anomaly_max": _safe_float(anomaly_values.max()),
        }
    result.update(
        {
            "n_anomalies": int(anomaly_mask.sum()),
            "anomaly_pct": _safe_float(anomaly_mask.sum() / len(df)),
            "anomaly_indices": anomaly_idx,
            "per_column": per_column,
        }
    )
    return result


def detect_outliers(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Run all three outlier methods and reconcile per numeric column."""
    thresholds = thresholds or get_settings().thresholds
    numeric_cols = _numeric_columns(df, thresholds)
    per_column: dict[str, Any] = {}
    for col in numeric_cols:
        series = df[col]
        iqr = iqr_outliers(series, thresholds.iqr_multiplier)
        mz = modified_zscore_outliers(series, DEFAULT_MAD_THRESHOLD)
        zsc = zscore_outliers(series, thresholds.zscore_threshold)
        iqr_set = set(iqr.get("outlier_indices", []))
        mz_set = set(mz.get("outlier_indices", []))
        zsc_set = set(zsc.get("outlier_indices", []))
        union = iqr_set | mz_set | zsc_set
        consensus = iqr_set & mz_set
        per_column[col] = {
            "iqr": iqr,
            "modified_zscore": mz,
            "zscore": zsc,
            "union_count": len(union),
            "consensus_count": len(consensus),
            "agreement": _safe_float(len(consensus) / len(union)) if union else None,
        }
    iforest = isolation_forest_outliers(df, thresholds)
    return {
        "numeric_columns": numeric_cols,
        "per_column": per_column,
        "isolation_forest": iforest,
    }


__all__ = [
    "DEFAULT_MAD_THRESHOLD",
    "detect_outliers",
    "isolation_forest_outliers",
    "iqr_outliers",
    "modified_zscore_outliers",
    "zscore_outliers",
]
