"""Grammar-of-Graphics chart selection and rendering for EDA.

Selects principled chart types per variable kind and per relationship
(following Wilkinson's Grammar of Graphics and Cleveland's perceptual
principles, catalogued in ``references/grammar-of-graphics-chart-selection.md``)
and, when the ``enable_visualization_render`` feature flag is on, renders the
selected charts to publication-quality PNGs via matplotlib (Agg backend).

The selector is pure logic and fully tested without matplotlib; rendering is
optional and degrades gracefully if matplotlib is unavailable.
"""

from __future__ import annotations

import logging
import math
from pathlib import Path
from typing import Any

import pandas as pd

from config import Settings, StatisticalThresholds, get_settings
from tools.statistical_engine import ColumnProfile, infer_column_kinds

logger = logging.getLogger(__name__)


def freedman_diaconis_bins(series: pd.Series) -> int | None:
    """Freedman & Diaconis (1981) bin count: bin_width = 2*IQR/n^(1/3).

    Returns an assumption-light, IQR-robust histogram bin count that adapts to
    spread and sample size. Returns None when the rule is undefined (too few
    values or zero IQR), letting callers fall back to "auto".
    """
    import numpy as np

    valid = series.dropna().astype(float)
    n = int(len(valid))
    if n < 2:
        return None
    q1 = float(np.quantile(valid, 0.25))
    q3 = float(np.quantile(valid, 0.75))
    iqr = q3 - q1
    data_range = float(valid.max()) - float(valid.min())
    if iqr <= 0 or data_range <= 0:
        return None
    bin_width = 2.0 * iqr / (n ** (1.0 / 3.0))
    if bin_width <= 0:
        return None
    nbins = int(math.ceil(data_range / bin_width))
    return max(1, min(nbins, 200))


def recommend_univariate_chart(profile: ColumnProfile) -> dict[str, Any]:
    """Select a chart for a single variable based on its kind and cardinality."""
    kind = profile.kind
    n = profile.non_null
    if n == 0:
        return {"chart": "none", "rationale": "No non-null values.", "encoding": {}}

    if kind in {"numeric_continuous", "numeric_discrete"}:
        if (
            profile.nunique <= get_settings().thresholds.cardinality_low_threshold
            and kind == "numeric_discrete"
        ):
            return {
                "chart": "bar",
                "rationale": "Low-cardinality discrete numeric; bar chart of counts.",
                "encoding": {"x": profile.name, "y": "count"},
            }
        return {
            "chart": "histogram",
            "rationale": (
                "Continuous numeric distribution; histogram shows shape/skew/outliers (Tukey)."
            ),
            "encoding": {"x": profile.name, "bins": "auto"},
        }
    if kind == "boolean":
        return {
            "chart": "bar",
            "rationale": "Binary variable; bar chart of category counts.",
            "encoding": {"x": profile.name, "y": "count"},
        }
    if kind == "datetime":
        return {
            "chart": "line",
            "rationale": "Temporal variable; sorted line shows trend/seasonality.",
            "encoding": {"x": profile.name, "y": "count", "freq": "auto"},
        }
    if kind == "identifier":
        return {"chart": "none", "rationale": "Identifier; not plotted.", "encoding": {}}
    # categorical / text
    if profile.nunique <= 30:
        return {
            "chart": "bar",
            "rationale": "Low-cardinality categorical; bar chart of counts (Cleveland).",
            "encoding": {"x": profile.name, "y": "count"},
        }
    return {
        "chart": "word_or_value_count",
        "rationale": "High-cardinality text; top-20 value counts.",
        "encoding": {"x": profile.name, "y": "count", "top_n": 20},
    }


def recommend_bivariate_chart(
    profile_a: ColumnProfile, profile_b: ColumnProfile, relationship: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Select a chart for a pair of variables."""
    ka, kb = profile_a.kind, profile_b.kind
    numeric = {"numeric_continuous", "numeric_discrete"}
    categorical = {"categorical_nominal", "categorical_ordinal"}
    name_a, name_b = profile_a.name, profile_b.name

    if ka in numeric and kb in numeric:
        return {
            "chart": "scatter",
            "rationale": (
                "Two numeric variables; scatter reveals linear/nonlinear structure (Anscombe)."
            ),
            "encoding": {"x": name_a, "y": name_b, "color": None, "trend": True},
        }
    if ka in categorical and kb in categorical:
        return {
            "chart": "grouped_bar",
            "rationale": "Two categorical variables; grouped/stacked bar shows association.",
            "encoding": {"x": name_a, "y": "count", "hue": name_b},
        }
    if (ka in categorical and kb in numeric) or (ka in numeric and kb in categorical):
        cat = name_a if ka in categorical else name_b
        num = name_b if ka in categorical else name_a
        n_groups = (profile_a if ka in categorical else profile_b).nunique
        if n_groups <= 8:
            return {
                "chart": "box",
                "rationale": (
                    "Categorical vs numeric; boxplot shows distribution per group (Tukey)."
                ),
                "encoding": {"x": cat, "y": num},
            }
        return {
            "chart": "violin",
            "rationale": "Many groups; violin shows distribution density per group.",
            "encoding": {"x": cat, "y": num},
        }
    if ka == "datetime" or kb == "datetime":
        return {
            "chart": "line",
            "rationale": "Temporal pair; line shows change over time.",
            "encoding": {
                "x": name_a if ka == "datetime" else name_b,
                "y": name_b if ka == "datetime" else name_a,
            },
        }
    return {"chart": "none", "rationale": "No standard bivariate chart.", "encoding": {}}


def build_chart_catalog(
    df: pd.DataFrame,
    profiles: dict[str, ColumnProfile] | None = None,
    relationships: dict[str, Any] | None = None,
    thresholds: StatisticalThresholds | None = None,
) -> dict[str, Any]:
    """Build a complete catalog of recommended charts (univariate + bivariate)."""
    thresholds = thresholds or get_settings().thresholds
    profiles = profiles or infer_column_kinds(df, thresholds)

    univariate = {name: recommend_univariate_chart(p) for name, p in profiles.items()}
    for name, spec in univariate.items():
        if spec.get("chart") == "histogram":
            fd = freedman_diaconis_bins(df[name]) if name in df.columns else None
            spec["encoding"]["bins"] = fd if fd is not None else "auto"
            spec["encoding"]["bins_method"] = "freedman_diaconis" if fd is not None else "auto"
    bivariate: dict[str, Any] = {}
    names = list(profiles)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            rel = None
            if relationships:
                rel = relationships.get("matrix", {}).get("pairs", {}).get(f"{a}|{b}")
            bivariate[f"{a}|{b}"] = recommend_bivariate_chart(profiles[a], profiles[b], rel)

    multivariate = recommend_multivariate(df, profiles, relationships, thresholds)
    return {
        "univariate": univariate,
        "bivariate": bivariate,
        "multivariate": multivariate,
    }


def recommend_multivariate(
    df: pd.DataFrame,
    profiles: dict[str, ColumnProfile],
    relationships: dict[str, Any] | None = None,
    thresholds: StatisticalThresholds | None = None,
) -> dict[str, Any]:
    """Recommend multivariate visualizations (pair plots, heatmaps)."""
    thresholds = thresholds or get_settings().thresholds
    numeric = [
        c for c, p in profiles.items() if p.kind in {"numeric_continuous", "numeric_discrete"}
    ]
    recommendations: dict[str, Any] = {}
    if len(numeric) >= 2:
        recommendations["correlation_heatmap"] = {
            "chart": "heatmap",
            "rationale": "Correlation heatmap summarizes all numeric pairwise relationships.",
            "encoding": {"matrix": numeric, "method": "pearson"},
        }
    if len(numeric) >= 3 and len(numeric) <= 10:
        recommendations["pair_plot"] = {
            "chart": "pair_plot",
            "rationale": "Pair plot (SPLOM) reveals multivariate structure and clusters.",
            "encoding": {"vars": numeric},
        }
    if relationships:
        ranked = relationships.get("strongest_relationships", [])
        if ranked:
            top = ranked[0]["pair"].split("|")
            if len(top) == 2 and all(t in profiles for t in top):
                recommendations["top_relationship_focus"] = {
                    "chart": "scatter",
                    "rationale": "Focus on the strongest measured relationship.",
                    "encoding": {"x": top[0], "y": top[1]},
                }
    return recommendations


def render_charts(
    df: pd.DataFrame,
    catalog: dict[str, Any] | None = None,
    output_dir: str | Path | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Render the chart catalog to PNG files (Agg backend).

    Returns a mapping of chart key -> file path (or skip reason). Honors the
    ``enable_visualization_render`` flag and degrades gracefully when
    matplotlib is unavailable.
    """
    settings = settings or get_settings()
    output: dict[str, Any] = {
        "files": {},
        "skipped": [],
        "enabled": bool(settings.flags.enable_visualization_render),
    }

    if not settings.flags.enable_visualization_render:
        output["skipped"].append("visualization rendering disabled via feature flag")
        return output

    if catalog is None:
        profiles = infer_column_kinds(df, settings.thresholds)
        catalog = build_chart_catalog(df, profiles, None, settings.thresholds)

    out = Path(output_dir) if output_dir else settings.root_dir / "assets" / "charts"
    out.mkdir(parents=True, exist_ok=True)

    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:  # noqa: BLE001
        output["skipped"].append(f"matplotlib unavailable: {exc}")
        return output

    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    # Correlation heatmap.
    if "correlation_heatmap" in catalog.get("multivariate", {}) and len(numeric_cols) >= 2:
        try:
            corr = df[numeric_cols].corr(method="pearson")
            fig, ax = plt.subplots(
                figsize=(max(6, len(numeric_cols) * 0.6), max(4, len(numeric_cols) * 0.6))
            )
            im = ax.imshow(corr.to_numpy(), vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
            ax.set_xticks(range(len(numeric_cols)))
            ax.set_yticks(range(len(numeric_cols)))
            ax.set_xticklabels(numeric_cols, rotation=45, ha="right")
            ax.set_yticklabels(numeric_cols)
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            ax.set_title("Pearson correlation heatmap")
            fig.tight_layout()
            path = out / "correlation_heatmap.png"
            fig.savefig(path, dpi=150)
            plt.close(fig)
            output["files"]["correlation_heatmap"] = str(path)
        except Exception as exc:  # noqa: BLE001
            output["skipped"].append(f"correlation_heatmap: {exc}")

    # Univariate histograms / bar charts.
    for name, spec in catalog.get("univariate", {}).items():
        chart = spec.get("chart")
        if chart in {"none", "word_or_value_count"}:
            continue
        try:
            series = df[name].dropna()
            if series.empty:
                continue
            fig, ax = plt.subplots(figsize=(8, 5))
            if chart == "histogram":
                bins = spec.get("encoding", {}).get("bins", "auto")
                ax.hist(series.astype(float), bins=bins, color="#4C72B0", edgecolor="white")
                ax.set_xlabel(name)
                ax.set_ylabel("count")
            elif chart == "bar":
                counts = series.value_counts().head(30)
                ax.bar(range(len(counts)), counts.values, color="#55A868", edgecolor="white")
                ax.set_xticks(range(len(counts)))
                ax.set_xticklabels([str(x) for x in counts.index], rotation=45, ha="right")
                ax.set_xlabel(name)
                ax.set_ylabel("count")
            elif chart == "line" and "datetime" in str(df[name].dtype).lower():
                ts = pd.to_datetime(series, errors="coerce").dropna()
                counts = ts.value_counts().sort_index()
                ax.plot(counts.index, counts.values, color="#C44E52")
                ax.set_xlabel(name)
                ax.set_ylabel("count")
            ax.set_title(f"Univariate: {name}")
            fig.tight_layout()
            path = out / f"univariate_{_safe_filename(name)}.png"
            fig.savefig(path, dpi=150)
            plt.close(fig)
            output["files"][f"univariate::{name}"] = str(path)
        except Exception as exc:  # noqa: BLE001
            output["skipped"].append(f"univariate::{name}: {exc}")

    # Top scatter plot.
    focus = catalog.get("multivariate", {}).get("top_relationship_focus")
    if focus:
        x, y = focus["encoding"]["x"], focus["encoding"]["y"]
        if x in df.columns and y in df.columns:
            try:
                fig, ax = plt.subplots(figsize=(8, 6))
                ax.scatter(
                    pd.to_numeric(df[x], errors="coerce"),
                    pd.to_numeric(df[y], errors="coerce"),
                    s=12,
                    alpha=0.6,
                    color="#4C72B0",
                )
                ax.set_xlabel(x)
                ax.set_ylabel(y)
                ax.set_title(f"{y} vs {x}")
                fig.tight_layout()
                path = out / f"scatter_{_safe_filename(x)}_{_safe_filename(y)}.png"
                fig.savefig(path, dpi=150)
                plt.close(fig)
                output["files"][f"scatter::{x}|{y}"] = str(path)
            except Exception as exc:  # noqa: BLE001
                output["skipped"].append(f"scatter::{x}|{y}: {exc}")

    return output


def _safe_filename(name: str) -> str:
    keep = "".join(ch if ch.isalnum() else "_" for ch in str(name))
    return keep[:40] or "col"


__all__ = [
    "build_chart_catalog",
    "freedman_diaconis_bins",
    "recommend_bivariate_chart",
    "recommend_multivariate",
    "recommend_univariate_chart",
    "render_charts",
]
