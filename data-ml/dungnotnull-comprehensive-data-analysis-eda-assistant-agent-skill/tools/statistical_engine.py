"""Deterministic descriptive-statistics engine for tabular datasets.

All numeric work the EDA skill promises is performed here, in pure Python on a
pandas ``DataFrame``/``Series``, so results are reproducible and testable
without any LLM. The engine:

* infers a refined column *semantic* type (continuous / discrete / nominal /
  ordinal / boolean / datetime / identifier / text), not just pandas dtype,
* computes full descriptive statistics per column (central tendency,
  dispersion, shape), and
* returns plain JSON-serializable dicts so sub-agents and the report
  synthesizer can consume them.

Edge cases (empty frames, all-missing columns, single-value columns,
non-numeric data) are handled explicitly and surfaced, never silently dropped.
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from config import StatisticalThresholds, get_settings

logger = logging.getLogger(__name__)

# Refined semantic column kinds, beyond pandas dtypes.
COLUMN_KINDS = (
    "numeric_continuous",
    "numeric_discrete",
    "categorical_nominal",
    "categorical_ordinal",
    "boolean",
    "datetime",
    "identifier",
    "text",
)

NUMERIC_KINDS = {"numeric_continuous", "numeric_discrete", "boolean"}
CATEGORICAL_KINDS = {"categorical_nominal", "categorical_ordinal", "boolean"}


@dataclass(frozen=True)
class ColumnProfile:
    """Lightweight profile returned by :func:`infer_column_kinds`."""

    name: str
    pandas_dtype: str
    kind: str
    non_null: int
    null: int
    nunique: int


# ---------------------------------------------------------------------------
# JSON-safe scalar conversion
# ---------------------------------------------------------------------------


def _to_py(value: Any) -> Any:
    """Convert numpy/pandas scalars to native JSON-serializable Python values."""
    if value is None:
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        f = float(value)
        return f if math.isfinite(f) else None
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, np.ndarray):
        return _to_py(value.tolist())
    if isinstance(value, (list, tuple)):
        return [_to_py(v) for v in value]
    if isinstance(value, dict):
        return {k: _to_py(v) for k, v in value.items()}
    return value


def _safe_float(x: Any) -> float | None:
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


# ---------------------------------------------------------------------------
# Column-type inference
# ---------------------------------------------------------------------------


def _looks_like_identifier(
    series: pd.Series, nunique: int, thresholds: StatisticalThresholds
) -> bool:
    """Heuristic: detect identifier columns without misclassifying all-unique
    continuous variables (e.g., a random float with uniqueness 1.0).

    An identifier is flagged when EITHER:
      * the column name carries an id-like hint AND uniqueness >= 0.9, OR
      * the dtype is integer-like AND uniqueness == 1.0 AND the cardinality is
        high (a high-cardinality key with no repeats).

    A float column that merely happens to be all-unique is NOT an identifier.
    """
    non_null = int(series.notna().sum())
    if non_null == 0:
        return False
    uniqueness = nunique / non_null
    name = str(series.name).lower()
    id_hints = ("id", "uuid", "guid", "code", "index", "key", "identifier")
    if any(hint in name for hint in id_hints) and uniqueness >= 0.9:
        return True
    is_integer_dtype = pd.api.types.is_integer_dtype(series.dtype)
    return bool(
        is_integer_dtype and uniqueness == 1.0 and non_null > thresholds.cardinality_high_threshold
    )


def infer_column_kind(series: pd.Series, thresholds: StatisticalThresholds | None = None) -> str:
    """Infer the refined semantic kind of a single column.

    The decision tree is deliberately explicit and documented so it can be
    audited and tuned via thresholds in :mod:`config.settings`.
    """
    thresholds = thresholds or get_settings().thresholds
    non_null_series = series.dropna()
    non_null = int(len(non_null_series))
    if non_null == 0:
        return "text"  # nothing to infer; default to text and flag in stats

    nunique = int(non_null_series.nunique())
    dtype = series.dtype

    # Boolean first (object columns of True/False or 0/1 with 2 uniques).
    if pd.api.types.is_bool_dtype(dtype) or (
        nunique <= 2
        and set(non_null_series.unique().tolist()).issubset(
            {True, False, "0", "1", "true", "false", "True", "False"}
        )
    ):
        return "boolean"

    # Datetime.
    if pd.api.types.is_datetime64_any_dtype(dtype):
        return "datetime"

    # Numeric: split continuous vs discrete by fraction of integer-valued rows.
    if pd.api.types.is_numeric_dtype(dtype):
        if _looks_like_identifier(series, nunique, thresholds):
            return "identifier"
        int_values = non_null_series.apply(
            lambda v: float(v).is_integer() if pd.notna(v) else False
        )
        int_fraction = float(int_values.mean()) if non_null else 0.0
        if int_fraction >= 0.95 and nunique <= thresholds.cardinality_high_threshold:
            return "numeric_discrete"
        return "numeric_continuous"

    # Datetime stored as object/strings: try to parse a sample.
    if pd.api.types.is_object_dtype(dtype):
        sample = non_null_series.head(min(100, non_null))
        parsed = pd.to_datetime(sample, errors="coerce")
        if parsed.notna().mean() >= 0.9:
            return "datetime"
        if _looks_like_identifier(series, nunique, thresholds):
            return "identifier"
        if nunique <= thresholds.cardinality_low_threshold:
            return "categorical_nominal"
        if nunique <= thresholds.cardinality_high_threshold:
            # Heuristic ordinal: low cardinality numeric-like categories.
            return (
                "categorical_ordinal"
                if _is_ordered_like(non_null_series)
                else "categorical_nominal"
            )
        return "text"

    return "text"


def _is_ordered_like(series: pd.Series) -> bool:
    """Heuristic: categories that look ordered (e.g., low/medium/high, ratings)."""
    ordered_markers = {
        "low",
        "medium",
        "high",
        "very low",
        "very high",
        "small",
        "large",
        "poor",
        "fair",
        "good",
        "excellent",
        "never",
        "rarely",
        "sometimes",
        "often",
        "always",
        "no",
        "maybe",
        "yes",
        "cold",
        "warm",
        "hot",
        "bad",
        "neutral",
    }
    values = {str(v).strip().lower() for v in series.dropna().unique()}
    if not values:
        return False
    if values.issubset(ordered_markers):
        return True
    # Numeric-like string categories ("1","2","3").
    try:
        nums = sorted(float(v) for v in values)
        return len(nums) >= 2 and all(
            isinstance(v, str) and v.replace(".", "", 1).isdigit() for v in values
        )
    except ValueError:
        return False


def infer_column_kinds(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, ColumnProfile]:
    """Return a :class:`ColumnProfile` for every column in ``df``."""
    thresholds = thresholds or get_settings().thresholds
    profiles: dict[str, ColumnProfile] = {}
    for name, series in df.items():
        non_null = int(series.notna().sum())
        null = int(series.isna().sum())
        nunique = int(series.dropna().nunique()) if non_null else 0
        kind = infer_column_kind(series, thresholds)
        profiles[str(name)] = ColumnProfile(
            name=str(name),
            pandas_dtype=str(series.dtype),
            kind=kind,
            non_null=non_null,
            null=null,
            nunique=nunique,
        )
    return profiles


# ---------------------------------------------------------------------------
# Descriptive statistics
# ---------------------------------------------------------------------------


def describe_numeric(
    series: pd.Series, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Full descriptive statistics for a numeric column.

    Central tendency: mean, median, mode, trimmed mean (10%).
    Dispersion: std, variance, range, IQR, CV, MAD.
    Shape: skewness, kurtosis (excess, Fisher), with a normality flag.
    """
    thresholds = thresholds or get_settings().thresholds
    total = int(len(series))
    null = int(series.isna().sum())
    non_null = total - null
    valid = series.dropna().astype(float)
    result: dict[str, Any] = {
        "kind": "numeric",
        "count": total,
        "non_null": non_null,
        "missing": null,
        "missing_pct": _safe_float(null / total) if total else None,
    }
    if non_null == 0:
        result.update(
            dict.fromkeys(
                (
                    "mean",
                    "median",
                    "mode",
                    "trimmed_mean_10pct",
                    "std",
                    "variance",
                    "min",
                    "max",
                    "range",
                    "q1",
                    "q3",
                    "iqr",
                    "mad",
                    "coefficient_of_variation",
                    "sum",
                    "skewness",
                    "kurtosis_excess",
                )
            )
        )
        result["note"] = "All values missing; no numeric statistics computed."
        return result

    arr = valid.to_numpy()

    def _mode(vals: np.ndarray) -> Any:
        m = pd.Series(vals).mode()
        return _to_py(m.iloc[0]) if not m.empty else None

    q1 = float(np.quantile(arr, 0.25)) if non_null else None
    q3 = float(np.quantile(arr, 0.75)) if non_null else None
    iqr = (q3 - q1) if (q1 is not None and q3 is not None) else None

    mean = float(np.mean(arr)) if non_null else None
    std = float(np.std(arr, ddof=1)) if non_null >= 2 else 0.0
    var = float(np.var(arr, ddof=1)) if non_null >= 2 else 0.0

    skew = 0.0
    kurt = 0.0
    if non_null >= 3 and std > 0:
        with np.errstate(invalid="ignore"):
            skew = _safe_float(stats.skew(arr, bias=False)) or 0.0
            kurt = _safe_float(stats.kurtosis(arr, fisher=True, bias=False)) or 0.0

    # Shapiro normality is capped to avoid cost/lag; only flagged, not required.
    normality_flag = None
    if 3 <= non_null <= 5000:
        try:
            with np.errstate(invalid="ignore"):
                stat_w, p_value = stats.shapiro(arr)
            normality_flag = {
                "test": "shapiro-wilk",
                "statistic": _safe_float(stat_w),
                "p_value": _safe_float(p_value),
                "reject_normality_at_alpha": bool(p_value < thresholds.significance_alpha),
                "alpha": thresholds.significance_alpha,
            }
        except Exception:  # noqa: BLE001 - shapiro can fail on edge inputs
            normality_flag = None

    mad = float(np.median(np.abs(arr - np.median(arr)))) if non_null else None
    cv = _safe_float(std / mean) if (mean is not None and mean != 0 and std is not None) else None
    range_val = (float(arr.max()) - float(arr.min())) if non_null else None

    result.update(
        {
            "mean": _safe_float(mean),
            "median": _safe_float(float(np.median(arr))) if non_null else None,
            "mode": _mode(arr),
            "trimmed_mean_10pct": _safe_float(stats.trim_mean(arr, 0.1)) if non_null >= 2 else None,
            "std": _safe_float(std),
            "variance": _safe_float(var),
            "min": _safe_float(float(arr.min())) if non_null else None,
            "max": _safe_float(float(arr.max())) if non_null else None,
            "range": _safe_float(range_val),
            "q1": _safe_float(q1),
            "q3": _safe_float(q3),
            "iqr": _safe_float(iqr),
            "mad": _safe_float(mad),
            "coefficient_of_variation": cv,
            "sum": _safe_float(float(arr.sum())) if non_null else None,
            "skewness": skew,
            "kurtosis_excess": kurt,
            "normality": normality_flag,
        }
    )
    return result


def describe_categorical(
    series: pd.Series, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Descriptive statistics for a categorical/boolean/text column."""
    thresholds = thresholds or get_settings().thresholds
    total = int(len(series))
    null = int(series.isna().sum())
    non_null = total - null
    valid = series.dropna()
    nunique = int(valid.nunique()) if non_null else 0

    result: dict[str, Any] = {
        "kind": "categorical",
        "count": total,
        "non_null": non_null,
        "missing": null,
        "missing_pct": _safe_float(null / total) if total else None,
        "nunique": nunique,
        "cardinality": _cardinality_band(nunique, thresholds),
    }
    if non_null == 0:
        result["note"] = "All values missing; no categorical statistics computed."
        return result

    counts = valid.value_counts()
    top_idx = counts.index[0]
    result.update(
        {
            "mode": _to_py(top_idx),
            "top_frequency": int(counts.iloc[0]),
            "top_frequency_pct": _safe_float(counts.iloc[0] / non_null),
            "second": _to_py(counts.index[1]) if len(counts) > 1 else None,
            "second_frequency": int(counts.iloc[1]) if len(counts) > 1 else None,
        }
    )

    distribution = {str(k): int(v) for k, v in counts.head(20).items()}
    result["distribution_top20"] = distribution
    result["imbalance_ratio"] = _categorical_imbalance(counts)
    if nunique == 1:
        result["note"] = "Constant column (single unique value)."
    return result


def _cardinality_band(nunique: int, thresholds: StatisticalThresholds) -> str:
    if nunique <= 1:
        return "constant"
    if nunique <= thresholds.cardinality_low_threshold:
        return "low"
    if nunique <= thresholds.cardinality_high_threshold:
        return "medium"
    return "high"


def _categorical_imbalance(counts: pd.Series) -> float | None:
    if counts.empty:
        return None
    if counts.iloc[0] == 0:
        return None
    return _safe_float(counts.min() / counts.max())


def describe_datetime(series: pd.Series) -> dict[str, Any]:
    total = int(len(series))
    null = int(series.isna().sum())
    non_null = total - null
    valid = pd.to_datetime(series.dropna(), errors="coerce").dropna()
    result: dict[str, Any] = {
        "kind": "datetime",
        "count": total,
        "non_null": non_null,
        "missing": null,
        "missing_pct": _safe_float(null / total) if total else None,
    }
    if valid.empty:
        result["note"] = "No parseable datetime values."
        return result
    span = valid.max() - valid.min()
    result.update(
        {
            "min": valid.min().isoformat(),
            "max": valid.max().isoformat(),
            "span_days": _safe_float(span.total_seconds() / 86400.0),
            "median": valid.median().isoformat(),
        }
    )
    return result


def describe_column(
    series: pd.Series,
    profile: ColumnProfile | None = None,
    thresholds: StatisticalThresholds | None = None,
) -> dict[str, Any]:
    """Dispatch a single column to the appropriate descriptive routine."""
    thresholds = thresholds or get_settings().thresholds
    if profile is None:
        profile = infer_column_kinds(series.to_frame(name=series.name), thresholds)[
            str(series.name)
        ]

    kind = profile.kind
    if kind in {"numeric_continuous", "numeric_discrete", "boolean"}:
        stats_dict = describe_numeric(series, thresholds)
        stats_dict["kind"] = kind
        return stats_dict
    if kind == "datetime":
        return describe_datetime(series)
    if kind == "identifier":
        return {
            "kind": "identifier",
            "count": int(len(series)),
            "non_null": profile.non_null,
            "missing": profile.null,
            "missing_pct": _safe_float(profile.null / len(series)) if len(series) else None,
            "nunique": profile.nunique,
            "uniqueness": _safe_float(profile.nunique / profile.non_null)
            if profile.non_null
            else None,
            "note": "Treated as an identifier; excluded from relationship analysis.",
        }
    return describe_categorical(series, thresholds)


def compute_descriptive_statistics(
    df: pd.DataFrame, thresholds: StatisticalThresholds | None = None
) -> dict[str, Any]:
    """Compute descriptive statistics for every column of ``df``.

    Returns a structured, JSON-serializable report keyed by column name, plus a
    dataset-level summary (shape, dtypes, memory usage, duplicate row count).
    """
    thresholds = thresholds or get_settings().thresholds
    n_rows, n_cols = df.shape
    summary: dict[str, Any] = {
        "n_rows": int(n_rows),
        "n_columns": int(n_cols),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_pct": _safe_float(df.duplicated().sum() / n_rows) if n_rows else None,
        "memory_bytes": int(df.memory_usage(deep=True).sum()),
        "dtypes": {str(c): str(df[c].dtype) for c in df.columns},
    }
    if n_rows == 0 or n_cols == 0:
        return {
            "summary": summary,
            "columns": {},
            "note": "Empty dataset; no per-column statistics computed.",
        }

    profiles = infer_column_kinds(df, thresholds)
    columns: dict[str, Any] = {}
    for name, profile in profiles.items():
        try:
            columns[name] = describe_column(df[name], profile, thresholds)
        except Exception as exc:  # noqa: BLE001 - never let one column kill the run
            logger.exception("Failed to describe column %s", name)
            columns[name] = {
                "kind": profile.kind,
                "error": str(exc),
                "error_type": type(exc).__name__,
            }
    return {"summary": summary, "columns": columns}


__all__ = [
    "COLUMN_KINDS",
    "ColumnProfile",
    "compute_descriptive_statistics",
    "describe_categorical",
    "describe_column",
    "describe_datetime",
    "describe_numeric",
    "infer_column_kind",
    "infer_column_kinds",
]
