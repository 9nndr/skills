"""Data-quality flagging for the EDA harness.

Converts the deterministic statistical outputs into a prioritized list of
machine-readable data-quality flags (info / warning / critical) covering
duplicates, missingness, constant columns, high-cardinality columns, class
imbalance, identifier leakage risk, and multicollinearity. The flags feed the
report synthesizer and the shared ``eda-report-artifact/v1`` schema.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from config import StatisticalThresholds, get_settings
from tools.statistical_engine import _safe_float, infer_column_kinds


def flag_duplicates(df: pd.DataFrame, thresholds: StatisticalThresholds) -> list[dict[str, Any]]:
    n = int(len(df))
    dup = int(df.duplicated().sum())
    pct = _safe_float(dup / n) if n else None
    if dup == 0:
        return []
    severity = (
        "critical" if (pct or 0) >= max(thresholds.duplicate_flag_threshold * 4, 0.2) else "warning"
    )
    return [
        {
            "id": "duplicate_rows",
            "severity": severity,
            "message": f"{dup} duplicate rows ({(pct or 0) * 100:.2f}% of dataset).",
            "columns": [],
        }
    ]


def flag_missingness(
    summary: dict[str, Any], thresholds: StatisticalThresholds
) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    for col, v in summary.get("per_column", {}).items():
        pct = v.get("missing_pct") or 0
        if pct >= thresholds.missing_high_rate_threshold:
            flags.append(
                {
                    "id": "high_missing",
                    "severity": "critical",
                    "message": f"Column '{col}' has {pct * 100:.1f}% missing values.",
                    "columns": [col],
                }
            )
        elif pct > 0:
            flags.append(
                {
                    "id": "some_missing",
                    "severity": "info",
                    "message": f"Column '{col}' has {pct * 100:.1f}% missing values.",
                    "columns": [col],
                }
            )
    return flags


def flag_constant_and_cardinality(
    df: pd.DataFrame, profiles: dict[str, Any], thresholds: StatisticalThresholds
) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    for name, p in profiles.items():
        if p.nunique <= 1 and p.non_null > 0:
            flags.append(
                {
                    "id": "constant_column",
                    "severity": "warning",
                    "message": (
                        f"Column '{name}' is constant (single unique value); no information."
                    ),
                    "columns": [name],
                }
            )
        elif (
            p.kind in {"categorical_nominal", "categorical_ordinal"}
            and p.nunique > thresholds.cardinality_high_threshold
        ):
            flags.append(
                {
                    "id": "high_cardinality_categorical",
                    "severity": "warning",
                    "message": (
                        f"Categorical column '{name}' has {p.nunique} unique values; "
                        "review for rare categories."
                    ),
                    "columns": [name],
                }
            )
        elif p.kind == "text" and p.nunique > thresholds.cardinality_high_threshold:
            flags.append(
                {
                    "id": "high_cardinality_text",
                    "severity": "info",
                    "message": (
                        f"Text column '{name}' has {p.nunique} unique values; treat as free text."
                    ),
                    "columns": [name],
                }
            )
    return flags


def flag_identifier_leakage(
    df: pd.DataFrame, profiles: dict[str, Any], thresholds: StatisticalThresholds
) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    for name, p in profiles.items():
        if p.kind == "identifier":
            uniqueness = (p.nunique / p.non_null) if p.non_null else 0
            flags.append(
                {
                    "id": "identifier_leakage_risk",
                    "severity": "warning",
                    "message": (
                        f"Column '{name}' looks like a high-uniqueness identifier "
                        f"(uniqueness={uniqueness:.2f}); exclude from modeling to avoid leakage."
                    ),
                    "columns": [name],
                }
            )
    return flags


def flag_class_imbalance(
    df: pd.DataFrame, profiles: dict[str, Any], thresholds: StatisticalThresholds
) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    for name, p in profiles.items():
        if p.kind not in {
            "categorical_nominal",
            "categorical_ordinal",
            "boolean",
            "numeric_discrete",
        }:
            continue
        if p.nunique < 2 or p.nunique > thresholds.cardinality_high_threshold:
            continue
        counts = df[name].dropna().value_counts()
        if counts.empty:
            continue
        ratio = _safe_float(counts.min() / counts.max())
        if ratio is None or ratio == 0:
            continue
        if ratio < thresholds.imbalance_severe_ratio:
            severity = "critical"
        elif ratio < thresholds.imbalance_moderate_ratio:
            severity = "warning"
        else:
            continue
        flags.append(
            {
                "id": "class_imbalance",
                "severity": severity,
                "message": (
                    f"Column '{name}' shows class imbalance (min/max ratio={ratio:.3f}); "
                    "use stratified sampling / re-weighting."
                ),
                "columns": [name],
            }
        )
    return flags


def flag_multicollinearity(
    relationships: dict[str, Any], thresholds: StatisticalThresholds
) -> list[dict[str, Any]]:
    flags: list[dict[str, Any]] = []
    for item in relationships.get("multicollinearity_flags", []):
        pair = item.get("pair", "")
        cols = pair.split("|")
        flags.append(
            {
                "id": "multicollinearity",
                "severity": "warning",
                "message": (
                    f"Strong correlation between '{cols[0]}' and '{cols[1]}' "
                    f"(|r|={abs(item.get('effect_size', 0)):.3f}); consider dropping/combining."
                ),
                "columns": cols,
            }
        )
    # Quantitative VIF-based multicollinearity (Marquardt 1970; O'Brien 2007).
    vif = relationships.get("vif") or {}
    for item in vif.get("flagged", []) if isinstance(vif, dict) else []:
        vif_val = item.get("vif")
        severity = "critical" if item.get("severity") == "severe" else "warning"
        vif_str = f"{vif_val:.1f}" if isinstance(vif_val, (int, float)) else "inf"
        flags.append(
            {
                "id": "vif_multicollinearity",
                "severity": severity,
                "message": (
                    f"Column '{item.get('column')}' has VIF={vif_str} "
                    f"({item.get('severity')} multicollinearity; VIF>=5 moderate, >=10 severe)."
                ),
                "columns": [str(item.get("column"))],
            }
        )
    return flags


def compute_data_quality_flags(
    df: pd.DataFrame,
    descriptive: dict[str, Any] | None = None,
    missing: dict[str, Any] | None = None,
    relationships: dict[str, Any] | None = None,
    thresholds: StatisticalThresholds | None = None,
) -> list[dict[str, Any]]:
    """Assemble the full data-quality flag list, deduplicated and ordered."""
    thresholds = thresholds or get_settings().thresholds
    profiles = infer_column_kinds(df, thresholds)
    descriptive = descriptive if descriptive is not None else {}
    missing = missing if missing is not None else {}
    relationships = relationships if relationships is not None else {}

    flags: list[dict[str, Any]] = []
    flags.extend(flag_duplicates(df, thresholds))
    flags.extend(flag_missingness(missing.get("summary", {}), thresholds))
    flags.extend(flag_constant_and_cardinality(df, profiles, thresholds))
    flags.extend(flag_identifier_leakage(df, profiles, thresholds))
    flags.extend(flag_class_imbalance(df, profiles, thresholds))
    flags.extend(flag_multicollinearity(relationships, thresholds))

    # Deduplicate by (id, frozenset(columns), message).
    seen: set[tuple] = set()
    unique: list[dict[str, Any]] = []
    for f in flags:
        key = (f["id"], tuple(sorted(f.get("columns", []))), f["message"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(f)

    severity_rank = {"critical": 0, "warning": 1, "info": 2}
    unique.sort(key=lambda f: severity_rank.get(f["severity"], 3))
    return unique


__all__ = [
    "compute_data_quality_flags",
    "flag_class_imbalance",
    "flag_constant_and_cardinality",
    "flag_duplicates",
    "flag_identifier_leakage",
    "flag_missingness",
    "flag_multicollinearity",
]
