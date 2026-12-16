"""Deterministic end-to-end EDA pipeline (the harness execution handler).

Wires every statistical tool into one reproducible run that produces the
shared ``eda-report-artifact/v1`` artifact, emits lifecycle events, and
validates the output before returning. The LLM-driven harness in
``skills/main.md`` calls :func:`run_eda` to perform all numeric work and then
synthesizes the narrative; this module never calls an LLM.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from config import Settings, get_settings
from tools.data_quality import compute_data_quality_flags
from tools.event_bus import get_default_bus
from tools.hooks import HarnessContext
from tools.missing_data import missing_data_report
from tools.outlier_detection import detect_outliers
from tools.relationship_tests import relationship_discovery
from tools.schema_validator import validate_artifact
from tools.statistical_engine import compute_descriptive_statistics, infer_column_kinds
from tools.visualization_selector import build_chart_catalog, render_charts

logger = logging.getLogger(__name__)

FRAMEWORKS_CITED = (
    "Tukey's Exploratory Data Analysis (1977)",
    "Anscombe (1973) - graphs complement statistics",
    "Grammar of Graphics (Wilkinson, 2005)",
    "Cleveland (1985) - perceptual graphing principles",
    "Freedman-Diaconis histogram rule (1981)",
    "CRISP-DM data understanding phase (Shearer, 2000)",
    "Missing data taxonomy (Rubin, 1976) + Little's MCAR test (1988)",
    "Isolation Forest (Liu, Ting & Zhou, 2008)",
    "Effect size conventions (Cohen, 1988)",
    "Pearson (1895) / Spearman (1904) correlation",
    "Cramer's V (1946) with Bergsma bias correction (2013)",
    "ANOVA (Fisher, 1925) + Levene/Brown-Forsythe (1960/1974)",
    "Holm-Bonferroni multiple-comparison correction (1979)",
    "Variance Inflation Factor (Marquardt, 1970; O'Brien, 2007)",
    "Shapiro-Wilk normality test (1965)",
)


def run_eda(
    df: pd.DataFrame,
    name: str | None = None,
    source: str | None = None,
    settings: Settings | None = None,
    context: HarnessContext | None = None,
    render: bool = False,
) -> dict[str, Any]:
    """Run the full deterministic EDA pipeline and return the v1 artifact."""
    settings = settings or get_settings()
    context = context or HarnessContext.create(settings=settings, bus=get_default_bus())
    context.emit(
        "harness.start", "eda-pipeline", {"n_rows": int(len(df)), "n_cols": int(df.shape[1])}
    )

    try:
        descriptive = _stage(
            "descriptive_statistics",
            lambda: compute_descriptive_statistics(df, settings.thresholds),
            context,
        )
        profiles = infer_column_kinds(df, settings.thresholds)
        missing = _stage(
            "missing_data", lambda: missing_data_report(df, settings.thresholds), context
        )
        outliers = _stage("outliers", lambda: detect_outliers(df, settings.thresholds), context)
        relationships = _stage(
            "relationships", lambda: relationship_discovery(df, settings.thresholds), context
        )
        viz = _stage(
            "visualization",
            lambda: build_chart_catalog(df, profiles, relationships, settings.thresholds),
            context,
        )
        flags = _stage(
            "data_quality_flags",
            lambda: compute_data_quality_flags(
                df, descriptive, missing, relationships, settings.thresholds
            ),
            context,
        )

        charts: dict[str, Any] = {}
        if render:
            charts = _stage(
                "render_charts", lambda: render_charts(df, viz, None, settings), context
            )

        key_findings = _derive_key_findings(
            df, descriptive, missing, outliers, relationships, flags
        )
        modeling_suggestions = _derive_modeling_suggestions(
            df, profiles, relationships, flags, settings
        )
        limitations = _derive_limitations(df, settings)

        artifact = {
            "schema_version": "eda-report-artifact/v1",
            "skill_id": settings.skill_id,
            "skill_slug": settings.skill_slug,
            "generated_at": date.today().isoformat(),
            "dataset": {
                "name": name,
                "source": source,
                "n_rows": int(df.shape[0]),
                "n_columns": int(df.shape[1]),
                "duplicate_rows": int(df.duplicated().sum()),
            },
            "descriptive_statistics": descriptive,
            "missing_data": missing,
            "outliers": outliers,
            "relationships": relationships,
            "visualization_catalog": viz,
            "data_quality_flags": flags,
            "key_findings": key_findings,
            "modeling_suggestions": modeling_suggestions,
            "confidence": _confidence(df, limitations, settings),
            "limitations": limitations,
            "frameworks_cited": list(FRAMEWORKS_CITED),
        }
        if charts:
            artifact["rendered_charts"] = charts

        errors = validate_artifact(artifact)
        if errors:
            context.emit(
                "gate.failed", "eda-pipeline", {"stage": "schema_validation", "errors": errors}
            )
            if settings.flags.strict_quality_gates:
                raise ValueError("EDA artifact failed validation: " + "; ".join(errors))
            else:
                artifact["_validation_warnings"] = errors
        context.emit(
            "harness.end", "eda-pipeline", {"flags": len(flags), "findings": len(key_findings)}
        )
        return artifact
    except Exception:
        context.emit("phase.error", "eda-pipeline", {"stage": "run_eda"})
        raise


def _stage(name: str, action: Callable[[], Any], context: HarnessContext) -> Any:
    context.emit("phase.start", name, {})
    result = action()
    context.emit("phase.end", name, {"result_type": type(result).__name__})
    return result


def _derive_key_findings(
    df: pd.DataFrame,
    descriptive: dict[str, Any],
    missing: dict[str, Any],
    outliers: dict[str, Any],
    relationships: dict[str, Any],
    flags: list[dict[str, Any]],
) -> list[str]:
    findings: list[str] = []
    summary = descriptive.get("summary", {})
    n_rows, n_cols = summary.get("n_rows", 0), summary.get("n_columns", 0)
    findings.append(f"Dataset has {n_rows} rows and {n_cols} columns.")

    critical = [f for f in flags if f["severity"] == "critical"]
    warnings = [f for f in flags if f["severity"] == "warning"]
    if critical:
        findings.append(
            f"{len(critical)} critical data-quality issue(s): "
            + "; ".join(f["message"] for f in critical[:3])
        )
    if warnings:
        findings.append(
            f"{len(warnings)} data-quality warning(s): "
            + "; ".join(f["message"] for f in warnings[:3])
        )

    overall_missing = missing.get("summary", {}).get("overall_missing_pct") or 0
    if overall_missing > 0:
        findings.append(f"Overall missingness is {overall_missing * 100:.2f}%.")
    little = missing.get("little_mcar_test", {})
    if little.get("decision") == "reject_mcar":
        findings.append("Little's MCAR test rejects MCAR; missingness is likely MAR/MNAR.")

    high_outlier_cols = []
    for col, od in outliers.get("per_column", {}).items():
        iqr_count = od.get("iqr", {}).get("n_outliers", 0)
        if iqr_count > 0:
            high_outlier_cols.append(f"{col} ({iqr_count} IQR)")
    if high_outlier_cols:
        findings.append("Outliers detected via IQR in: " + ", ".join(high_outlier_cols[:5]) + ".")

    strongest = relationships.get("strongest_relationships", [])
    if strongest:
        top = strongest[0]
        findings.append(
            f"Strongest relationship: {top['pair']} ({top['test']}, "
            f"effect={top['effect_size']:.3f}, {top['strength']})."
        )

    if not findings:
        findings.append("No notable issues detected; dataset appears clean for exploration.")
    return findings


def _derive_modeling_suggestions(
    df: pd.DataFrame,
    profiles: dict[str, Any],
    relationships: dict[str, Any],
    flags: list[dict[str, Any]],
    settings: Settings,
) -> list[dict[str, Any]]:
    suggestions: list[dict[str, Any]] = []
    id_flags = [f for f in flags if f["id"] == "identifier_leakage_risk"]
    if id_flags:
        suggestions.append(
            {
                "suggestion": "Drop identifier columns before modeling to prevent leakage.",
                "rationale": "High-uniqueness identifiers memorize rows rather than generalizing.",
                "priority": "high",
            }
        )
    mc = relationships.get("multicollinearity_flags", [])
    if mc:
        suggestions.append(
            {
                "suggestion": (
                    "Address multicollinearity via feature selection, PCA, or regularization."
                ),
                "rationale": f"{len(mc)} strongly correlated numeric pair(s) detected.",
                "priority": "medium",
            }
        )
    imb = [f for f in flags if f["id"] == "class_imbalance"]
    if imb:
        suggestions.append(
            {
                "suggestion": (
                    "Use stratified sampling and consider re-weighting or "
                    "resampling for imbalanced targets."
                ),
                "rationale": "Detected class imbalance in "
                + ", ".join(f["columns"][0] for f in imb[:3])
                + ".",
                "priority": "medium",
            }
        )
    missing_critical = [f for f in flags if f["id"] == "high_missing"]
    if missing_critical:
        suggestions.append(
            {
                "suggestion": (
                    "Apply MAR-aware imputation (e.g., multiple imputation) "
                    "for high-missingness columns, or drop them."
                ),
                "rationale": (
                    f"{len(missing_critical)} column(s) exceed the high-missingness threshold."
                ),
                "priority": "high",
            }
        )
    suggestions.append(
        {
            "suggestion": (
                "Split data before any feature engineering to avoid leakage; "
                "validate discovered relationships on a holdout."
            ),
            "rationale": (
                "CRISP-DM data-understanding best practice: separate understanding from modeling."
            ),
            "priority": "high",
        }
    )
    return suggestions


def _derive_limitations(df: pd.DataFrame, settings: Settings) -> list[str]:
    limitations: list[str] = []
    if len(df) < settings.thresholds.min_samples_for_test:
        limitations.append(
            f"Sample size ({len(df)}) is below the "
            f"{settings.thresholds.min_samples_for_test}-row threshold for "
            "reliable inference."
        )
    if not settings.flags.enable_isolation_forest:
        limitations.append("Isolation Forest outlier detection was disabled via feature flag.")
    if not settings.flags.enable_web_search:
        limitations.append("Web search unavailable; knowledge base used as offline fallback.")
    if df.shape[1] > 100:
        limitations.append(
            "Wide dataset; pairwise tests are computed but may need "
            "dimensionality reduction for tractability."
        )
    return limitations


def _confidence(df: pd.DataFrame, limitations: list[str], settings: Settings) -> str:
    if len(df) < settings.thresholds.min_samples_for_test:
        return "low"
    if any("disabled via feature flag" in lim or "unavailable" in lim for lim in limitations):
        return "medium"
    return "high"


def save_artifact(artifact: dict[str, Any], path: str | Path) -> Path:
    """Write the artifact to a JSON file."""
    import json

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(artifact, indent=2, default=str), encoding="utf-8")
    return path


__all__ = ["run_eda", "save_artifact", "FRAMEWORKS_CITED"]
