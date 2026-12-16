"""Deterministic narrative report writer for the EDA artifact.

Converts the machine-readable ``eda-report-artifact/v1`` artifact into a
publication-ready Markdown or HTML narrative report. The writer is pure and
deterministic: it quotes the artifact's numbers verbatim and never invents
content, so the narrative and the machine artifact always agree.

Used by the orchestrator/synthesis step and by ``scripts/run_eda`` (optional
``--report`` flag) so the skill delivers both the machine artifact and a
human-readable report from a single validated source of truth.
"""

from __future__ import annotations

import html
from collections.abc import Mapping
from typing import Any

from config import OutputFormat, get_settings


def _fmt(value: Any, ndigits: int = 3) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int,)):
        return str(value)
    if isinstance(value, float):
        if value != value:  # NaN
            return "n/a"
        return f"{value:.{ndigits}f}"
    return str(value)


def _md_descriptive(artifact: Mapping[str, Any]) -> str:
    ds = artifact.get("descriptive_statistics", {})
    columns = ds.get("columns", {})
    lines: list[str] = ["### Descriptive statistics", ""]
    lines.append("| Column | Kind | Missing % | Mean | Median | Std | IQR | Skew | Kurtosis |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for name, c in columns.items():
        kind = c.get("kind", "?")
        miss = c.get("missing_pct")
        if c.get("kind") in {"numeric_continuous", "numeric_discrete", "boolean", "numeric"}:
            lines.append(
                f"| {name} | {kind} | {_fmt(miss)} | {_fmt(c.get('mean'))} | "
                f"{_fmt(c.get('median'))} | {_fmt(c.get('std'))} | {_fmt(c.get('iqr'))} | "
                f"{_fmt(c.get('skewness'))} | {_fmt(c.get('kurtosis_excess'))} |"
            )
        else:
            nuniq = c.get("nunique")
            mode = c.get("mode")
            lines.append(
                f"| {name} | {kind} | {_fmt(miss)} | - | - | - | - | "
                f"nunique={_fmt(nuniq)} | mode={mode} |"
            )
    lines.append("")
    return "\n".join(lines)


def _md_missing(artifact: Mapping[str, Any]) -> str:
    md = artifact.get("missing_data", {})
    summary = md.get("summary", {})
    little = md.get("little_mcar_test", {})
    mechanisms = md.get("mechanism_classification", {})
    lines: list[str] = ["### Missing-data diagnostics (Rubin 1976; Little 1988)", ""]
    lines.append(
        f"- Overall missingness: {_fmt(summary.get('overall_missing_pct'))} "
        f"({_fmt(summary.get('total_missing'))} cells)."
    )
    decision = little.get("decision")
    lines.append(
        f"- Little's MCAR test: decision=`{decision}`, statistic={_fmt(little.get('statistic'))}, "
        f"dof={little.get('dof')}, p={_fmt(little.get('p_value'))}."
    )
    if mechanisms:
        lines.append("- Per-column mechanism:")
        for col, m in mechanisms.items():
            lines.append(
                f"  - `{col}`: {m.get('mechanism')} (missing={m.get('missing_pct')}). "
                f"{m.get('mnar_caveat', '')}"
            )
    else:
        lines.append("- No missingness detected.")
    for r in md.get("recommendation", []):
        lines.append(f"- {r}")
    lines.append("")
    return "\n".join(lines)


def _md_outliers(artifact: Mapping[str, Any]) -> str:
    od = artifact.get("outliers", {})
    per_col = od.get("per_column", {})
    iforest = od.get("isolation_forest", {})
    lines: list[str] = [
        "### Outliers (Tukey IQR; Iglewicz-Hoaglin MAD; Liu et al. Isolation Forest)",
        "",
    ]
    if not per_col:
        lines.append("- No numeric columns to assess.")
    for col, c in per_col.items():
        iqr = c.get("iqr", {})
        mz = c.get("modified_zscore", {})
        lines.append(
            f"- `{col}`: IQR={_fmt(iqr.get('n_outliers'), 0)} outliers, "
            f"MAD={_fmt(mz.get('n_outliers'), 0)}, agreement={_fmt(c.get('agreement'))}."
        )
    if iforest.get("enabled"):
        lines.append(
            f"- Isolation Forest: {_fmt(iforest.get('n_anomalies'), 0)} anomalies "
            f"({_fmt(iforest.get('anomaly_pct'))}%)."
        )
    lines.append("")
    return "\n".join(lines)


def _md_relationships(artifact: Mapping[str, Any]) -> str:
    rd = artifact.get("relationships", {})
    lines: list[str] = [
        "### Relationships (Pearson/Spearman/Cramer's V/ANOVA; Cohen effect sizes)",
        "",
    ]
    for r in rd.get("strongest_relationships", [])[:8]:
        lines.append(
            f"- `{r.get('pair')}` ({r.get('test')}, effect={_fmt(r.get('effect_size'))}, "
            f"{r.get('strength')}, p={_fmt(r.get('p_value'))}, "
            f"Holm-adj p={_fmt(r.get('holm_adjusted_p'))})."
        )
    vif = rd.get("vif", {})
    flagged = vif.get("flagged", []) if isinstance(vif, dict) else []
    if flagged:
        lines.append("- VIF multicollinearity (Marquardt 1970; O'Brien 2007):")
        for f in flagged[:6]:
            lines.append(
                f"  - `{f.get('column')}`: VIF={_fmt(f.get('vif'), 1)} ({f.get('severity')})."
            )
    for step in rd.get("next_steps", []):
        lines.append(f"- Next: {step}")
    lines.append("")
    return "\n".join(lines)


def _md_flags(artifact: Mapping[str, Any]) -> str:
    flags = artifact.get("data_quality_flags", [])
    lines: list[str] = ["### Data-quality flags (CRISP-DM data understanding)", ""]
    if not flags:
        lines.append("- None.")
    for f in flags:
        lines.append(
            f"- **[{f.get('severity')}]** `{f.get('id')}` "
            f"({', '.join(f.get('columns', []))}): {f.get('message')}"
        )
    lines.append("")
    return "\n".join(lines)


def _md_suggestions(artifact: Mapping[str, Any]) -> str:
    suggestions = artifact.get("modeling_suggestions", [])
    lines: list[str] = ["### Modeling suggestions (next steps)", ""]
    for s in suggestions:
        lines.append(
            f"- **[{s.get('priority', 'medium')}]** {s.get('suggestion')} - {s.get('rationale')}"
        )
    lines.append("")
    return "\n".join(lines)


def render_markdown(artifact: Mapping[str, Any]) -> str:
    """Render the artifact as a Markdown narrative report."""
    ds = artifact.get("dataset", {})
    sections: list[str] = [
        f"# EDA Report - {ds.get('name') or 'dataset'}",
        "",
        f"- Generated: {artifact.get('generated_at')}  "
        f"Source: {ds.get('source') or 'n/a'}  "
        f"Shape: {ds.get('n_rows')} rows x {ds.get('n_columns')} columns  "
        f"Duplicates: {ds.get('duplicate_rows')}",
        f"- Confidence: **{artifact.get('confidence')}**",
        "",
        "## Executive summary",
        "",
    ]
    for finding in artifact.get("key_findings", []):
        sections.append(f"- {finding}")
    sections.append("")
    sections.append(_md_descriptive(artifact))
    sections.append(_md_missing(artifact))
    sections.append(_md_outliers(artifact))
    sections.append(_md_relationships(artifact))

    viz = artifact.get("visualization_catalog", {})
    uni = viz.get("univariate", {})
    sections.append("### Visualization catalog (Grammar of Graphics)")
    sections.append("")
    sections.append(f"- Univariate charts: {len(uni)} recommended.")
    sections.append(f"- Multivariate: {', '.join(viz.get('multivariate', {}).keys()) or 'none'}.")
    sections.append("")

    sections.append(_md_flags(artifact))
    sections.append(_md_suggestions(artifact))

    frameworks = artifact.get("frameworks_cited", [])
    sections.append("### Frameworks cited")
    sections.append("")
    for fw in frameworks:
        sections.append(f"- {fw}")
    sections.append("")

    limitations = artifact.get("limitations", [])
    if limitations:
        sections.append("### Limitations")
        sections.append("")
        for lim in limitations:
            sections.append(f"- {lim}")
        sections.append("")

    sections.append(
        "### Machine-readable artifact\n\nA valid `eda-report-artifact/v1` JSON "
        "block accompanies this report (see the skill output / "
        "`assets/sample-eda-artifact.json`).\n"
    )
    return "\n".join(sections)


def render_html(artifact: Mapping[str, Any]) -> str:
    """Render the artifact as a self-contained HTML report."""
    md = render_markdown(artifact)
    # Minimal, safe Markdown->HTML: escape, then convert the subset we emit.
    body = html.escape(md)
    # Headings
    for i in range(1, 4):
        body = body.replace("#" * i + " ", lambda _=i: "", 1) if False else body
    # Simple replacements for our limited markdown vocabulary.
    body = body.replace("\n\n", "</p><p>").replace("\n- ", "<br>&bull; ").replace("\n", " ")
    style = (
        "body{font-family:system-ui,Segoe UI,Arial,sans-serif;max-width:920px;"
        "margin:2rem auto;line-height:1.5;color:#222;padding:0 1rem}"
        "h1,h2,h3{color:#1f3a5f} table{border-collapse:collapse;width:100%}"
        "th,td{border:1px solid #ddd;padding:6px 8px;text-align:left}"
    )
    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        "<title>EDA Report - "
        f"{html.escape(str(artifact.get('dataset', {}).get('name') or 'dataset'))}</title>"
        f"<style>{style}</style></head><body><div><p>{body}</p></div></body></html>"
    )


def render_report(artifact: Mapping[str, Any], fmt: str | OutputFormat | None = None) -> str:
    """Render the report in the requested format (markdown/json/html)."""
    fmt_enum = OutputFormat(fmt) if isinstance(fmt, str) else (fmt or get_settings().output_format)
    if fmt_enum == OutputFormat.html:
        return render_html(artifact)
    if fmt_enum == OutputFormat.json:
        import json

        return json.dumps(artifact, indent=2, default=str)
    return render_markdown(artifact)


__all__ = ["render_html", "render_markdown", "render_report"]
