# CLAUDE.md - Comprehensive Data Analysis & EDA Assistant

**Skill name:** `comprehensive-data-analysis`
**Tagline:** End-to-end exploratory data analysis on any tabular dataset.
**Cluster:** `data-science`  ·  **Skill id:** 47
**Current phase:** Complete (all phases delivered).

## Purpose

A skill that performs thorough, reproducible exploratory data analysis on any
tabular dataset: descriptive statistics, distribution/shape analysis,
missing-data diagnostics, outlier detection, relationship discovery,
auto-selected visualizations, and a framework-grounded EDA report.

## When to trigger this skill

Trigger whenever the user submits a tabular dataset (CSV/TSV/Excel/JSON/Parquet
path, inline rows, or an uploaded file) and wants exploratory analysis - even
without exact keywords. Infer intent from context: "describe this dataset",
"find outliers", "is there missing data?", "what correlates?", "EDA on this
CSV", "profile this table".

## How to reason within this skill

1. **Ground answers in the knowledge base.** Consult
   `SECOND-BRAIN-KNOWLEDGE-PAPER.md` and the `references/` extracts. Prefer
   citing/paraphrasing these frameworks over generic or unsupported claims.
2. **Do all numeric work via the deterministic engine.** Use
   `tools/pipeline.run_eda()` (or `scripts/run_eda.py`) for every statistic;
   never recompute by hand or fabricate numbers. Synthesize narrative around
   the artifact, never invent findings.
3. **Apply the core methodologies explicitly** - name the framework you use
   ("using IQR with k=1.5 per Tukey...", "per Rubin, this is MAR...").
4. **Match output structure to the task** - use the templates in
   `references/prompt-templates.md` and the `eda-report-artifact/v1` schema.
5. **Respect the skill registry.** The router's plan must follow
   `SkillRegistry.execution_order`; sub-agents map to their `tools/` handlers.
6. **Stay within scope** (EDA / data understanding). Feature engineering,
   modeling, and evaluation are *next steps*, reported as suggestions.
7. **Ask only when necessary.** Prefer proceeding with a clearly stated
   reasonable assumption over stalling.

## Harness flow summary

1. **Intake/load** - `scripts/ingest_dataset` (or `Read`).
2. **CoT router** - `skills/router.md` -> execution plan + column profiles.
3. **Deterministic sub-agents** (dependency order) -> `tools/*` handlers.
4. **Synthesis** - `skills/sub-report-synthesis.md` -> `eda-report-artifact/v1`.
5. **Devil's-advocate review** of top findings.
6. **Quality gates** - `tools/schema_validator` (schema + semantic).
7. **Deliver** narrative + machine-readable artifact.

## Sub-skills (in `skills/`)

`sub-descriptive-statistics`, `sub-missing-data-diagnostics`,
`sub-outlier-detection`, `sub-relationship-discovery`,
`sub-visualization-selector`, `sub-data-quality-flagging`,
`sub-report-synthesis`, plus the `eda-router`.

## Tools required

Read, Write, Bash (run `tools/*` and `scripts/*`), plus the deterministic
Python handlers. WebSearch/WebFetch optional (offline fallback to the local
knowledge base).

## Quality gates (non-skippable)

- Every data-quality flag has id, severity, message.
- At least one named, citable framework is referenced.
- Artifact passes `eda-report-artifact/v1` schema + semantic validation.
- No silent assumptions; unknowns and limitations surfaced.
- Devil's-advocate review of top findings before output.

## Graceful degradation

- LLM synthesis fails + `graceful_llm_fallback` on -> deliver the deterministic
  artifact with a note.
- WebSearch/WebFetch unavailable -> fall back to
  `SECOND-BRAIN-KNOWLEDGE-PAPER.md` + `references/`; state reduced confidence.
- Isolation Forest disabled (flag) or inapplicable -> note, not failure.
- matplotlib unavailable -> chart catalog returned without renders.

## Reference docs

- `SKILL.md` - skill registry documentation
- `PROJECT-detail.md` - full technical spec
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` - phase roadmap (100% complete)
- `SECOND-BRAIN-KNOWLEDGE-PAPER.md` - living domain knowledge base
- `references/` - per-framework operational extracts
- `assets/architecture-diagram.md` - system diagram
- `docs/` - shared schema + cross-skill reuse map

## Tone

Professional, precise, honest about uncertainty. Where the evidence base is
mixed or contested, say so. Do not fabricate citations or statistics beyond
what the engine computes. Encourage professional consultation where the topic
genuinely warrants it.
