---
name: comprehensive-data-analysis
description: Perform thorough exploratory data analysis (EDA) on any tabular dataset - descriptive statistics, missing-data diagnostics (MCAR/MAR/MNAR), outlier detection (IQR/Z-score/Isolation Forest), correlation/association tests (Pearson, Spearman, Cramer's V, ANOVA), auto-selected visualizations, and a framework-grounded EDA report. Invoke /comprehensive-data-analysis when a user submits a tabular dataset (CSV/Excel/JSON/Parquet) and wants a structured, reproducible EDA.
---

# SKILL.md - Comprehensive Data Analysis & EDA Assistant (Skill Registry)

This file is both the skill trigger (front matter) and the **skill registry
documentation**: it explains how the skill's capabilities are registered,
resolved, executed, and validated, and where the input/output JSON schemas
live. The actual sub-agent prompts live in `skills/` and the deterministic
execution handlers live in `tools/`.

## 1. What this skill does

It performs thorough, reproducible exploratory data analysis on any tabular
dataset following established statistical best practices:

- **Descriptive statistics**: central tendency, dispersion, skewness,
  kurtosis, quantiles, coefficient of variation, normality flag - per column.
- **Column-type inference**: refined semantic kinds (continuous, discrete,
  nominal, ordinal, boolean, datetime, identifier, text) - not just pandas
  dtypes - so the correct tests and charts are chosen.
- **Missing-data diagnostics**: Rubin's MCAR/MAR/MNAR taxonomy, Little's MCAR
  test, co-missingness correlation, per-column mechanism classification.
- **Outlier detection**: IQR (Tukey), modified Z-score (MAD), classic Z-score,
  and Isolation Forest, reconciled per column.
- **Relationship discovery**: Pearson, Spearman, Cramer's V, ANOVA +
  eta-squared, point-biserial, with effect sizes and significance.
- **Visualization selection**: Grammar-of-Graphics chart selection per
  variable kind/relationship, optionally rendered to publication-quality PNGs.
- **Data-quality flagging**: duplicates, missingness, constant/high-cardinality
  columns, identifier leakage, class imbalance, multicollinearity.
- **Structured EDA report**: the machine-readable `eda-report-artifact/v1`
  JSON artifact plus a narrative summary, key findings, and modeling
  suggestions.

## 2. When to trigger

Trigger whenever the user submits a tabular dataset artifact (file path, inline
rows, CSV/Excel/JSON/Parquet) and wants exploratory analysis, even without the
exact keywords - infer intent from context: "describe this dataset",
"find outliers", "is there missing data?", "what correlates?", "EDA on this
CSV", "profile this table".

## 3. Skill registry architecture (how skills are registered, resolved, executed, validated)

The skill uses a **modular skill-registry pattern**. Every capability is a
`SkillRecord` in `assets/skill-registry.json`, validated against
`assets/skill-registry-schema.json` (schema `eda-skill-registry/v1`). The
runtime registry (`config/skill_registry.py`) loads the manifest, validates
every record, resolves skills by name, derives a dependency-respecting
execution order, and exposes the input/output JSON schemas the harness uses to
validate each stage's payload.

### 3.1 Registration

Each record declares: `name`, `description`, `kind`
(`orchestrator` | `router` | `sub-agent` | `tool` | `hook`), `path` (the
markdown prompt), `role`, `inputs_schema`, `outputs_schema`, `depends_on`,
`quality_gates`, and `enabled`. Registration runs through
`SkillRegistry.register()`, which validates via `validate_skill_record()` (a
hand-written validator mirroring the JSON schema) before adding the record.

### 3.2 Resolution

`SkillRegistry.resolve(name)` returns an enabled record or raises
`SkillRegistryError`. `SkillRegistry.execution_order(root)` performs an
iterative topological sort over `depends_on` so the harness invokes sub-agents
only after their upstream data is ready (e.g., `sub-missing-data-diagnostics`
depends on `sub-descriptive-statistics`).

### 3.3 Execution

The orchestrator (`skills/main.md`) runs in this order:

1. **Intake** - load/validate the dataset; publish `dataset.loaded`.
2. **Chain-of-thought router** (`skills/router.md`) - infer column profiles
   and emit an execution plan that maps each sub-agent to its deterministic
   tool handler.
3. **Deterministic sub-agents** (in dependency order) - each sub-agent's
   prompt points to a real Python handler in `tools/`:
   - `sub-descriptive-statistics` -> `tools/statistical_engine.py`
   - `sub-missing-data-diagnostics` -> `tools/missing_data.py`
   - `sub-outlier-detection` -> `tools/outlier_detection.py`
   - `sub-relationship-discovery` -> `tools/relationship_tests.py`
   - `sub-visualization-selector` -> `tools/visualization_selector.py`
   - `sub-data-quality-flagging` -> `tools/data_quality.py`
   - `sub-report-synthesis` -> `tools/pipeline.py`
4. **Synthesis + quality gates** - `sub-report-synthesis` assembles the
   `eda-report-artifact/v1` artifact; the orchestrator runs a devil's-advocate
   review of the top findings and validates the artifact.
5. **Emit** - deliver the narrative report + machine-readable artifact.

All numeric work is done deterministically in Python (`tools/pipeline.py` ->
`run_eda()`); the LLM is only used for routing reasoning, narrative
synthesis, and chart-text. This keeps results reproducible and cheap.

### 3.4 Validation

- **Registry manifest**: `config/skill_registry.py::validate_manifest` and the
  JSON schema (`assets/skill-registry-schema.json`).
- **Stage payloads**: each record's `inputs_schema`/`outputs_schema` describe
  the expected shapes.
- **Final artifact**: `tools/schema_validator.py` runs JSON Schema validation
  (`assets/eda-report-schema.json`, `eda-report-artifact/v1`) plus semantic
  quality-gate checks.

## 4. Input / Output JSON schemas

### Input (to the orchestrator)
```json
{
  "dataset": "<path | DataFrame | inline rows>",
  "name": "optional friendly name",
  "source": "optional provenance",
  "focus": "optional user focus (e.g., 'outliers', 'missingness')"
}
```

### Output artifact (`eda-report-artifact/v1`)

Full schema: `assets/eda-report-schema.json`. Required top-level fields:

| Field | Type | Notes |
|-------|------|-------|
| `schema_version` | const `"eda-report-artifact/v1"` | |
| `skill_id` | const `47` | |
| `skill_slug` | const `"comprehensive-data-analysis"` | |
| `generated_at` | ISO date | |
| `dataset` | object | `name`, `source`, `n_rows`, `n_columns`, `duplicate_rows` |
| `descriptive_statistics` | object | `summary`, `columns` |
| `missing_data` | object | summary + Little's test + mechanism classification |
| `outliers` | object | per-column IQR/MAD/Z-score + Isolation Forest |
| `relationships` | object | strongest/significant relationships + multicollinearity |
| `visualization_catalog` | object | univariate/bivariate/multivariate chart specs |
| `data_quality_flags` | array | each `{id, severity, message, columns}` |
| `key_findings` | non-empty array[string] | |
| `modeling_suggestions` | array | each `{suggestion, rationale, priority}` |
| `confidence` | enum `high|medium|low` | |
| `frameworks_cited` | unique non-empty array[string] | |

### Data-quality flag object
```json
{ "id": "identifier_leakage_risk", "severity": "warning",
  "message": "Column 'id' looks like a high-uniqueness identifier...",
  "columns": ["id"] }
```

### Modeling-suggestion object
```json
{ "suggestion": "Drop identifier columns before modeling.",
  "rationale": "High-uniqueness identifiers memorize rows.",
  "priority": "high" }
```

## 5. Frameworks applied (cite at least one in every report)

The skill actively computes 15 named methods; every artifact cites its
scientific basis. Full traceability (key finding -> applied file/mechanism) for
24 papers is in `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`. Highlights:

- **Tukey (1977)** - shape/outlier philosophy, IQR; **Anscombe (1973)** - graphs
  complement statistics.
- **Grammar of Graphics (Wilkinson, 2005)** + **Cleveland (1985)** + **Tufte
  (2001)** - principled chart selection and perceptual encoding.
- **Freedman-Diaconis (1981)** - IQR-robust histogram bin rule.
- **CRISP-DM data understanding (Shearer, 2000)** - scope/checklist grounding.
- **Missing-data taxonomy (Rubin, 1976)** + **Little's MCAR test (1988)** +
  **Schafer (1997)** multiple-imputation guidance.
- **Isolation Forest (Liu, Ting & Zhou, 2008)** + **Rousseeuw & Leroy (1987)** /
  **Iglewicz & Hoaglin (1993)** robust MAD outlier rules.
- **Pearson (1895)** / **Spearman (1904)** correlation; **Cramer's V (1946)**
  with **Bergsma (2013)** bias correction; **ANOVA (Fisher, 1925)** +
  **Levene/Brown-Forsythe (1960/1974)** equal-variance checks.
- **Holm-Bonferroni (1979)** multiple-comparison correction.
- **Variance Inflation Factor (Marquardt, 1970; O'Brien, 2007)** quantitative
  multicollinearity.
- **Shapiro-Wilk (1965)** normality flag; **Cohen (1988)** effect-size bands.

Operational extracts live in `references/` (one file per framework cluster).

## 6. Quality gates (non-skippable)

1. Every data-quality flag has `id`, `severity`, `message`.
2. At least one named, citable framework is referenced.
3. The artifact passes schema + semantic validation (`eda-report-artifact/v1`).
4. No silent assumptions; unknowns and limitations surfaced explicitly.
5. A devil's-advocate review challenges the top findings before output.

## 7. Hooks, tools, and graceful degradation

- **Hooks** (`tools/hooks.py`): `LifecycleHooks` (pre/post), `StateStore`
  (state synchronization), abort-on-gate-failure. **Event bus**
  (`tools/event_bus.py`): structured `harness.start`/`phase.*`/`gate.*` events
  with a `NullEventBus` when `EDA_EMIT_EVENTS=false`.
- **Feature flags** (`config/settings.py::FeatureFlags`): toggle Isolation
  Forest, web search, chart rendering, knowledge updater, CoT router, strict
  gates, event emission, and graceful LLM fallback.
- **Graceful fallbacks**: offline knowledge updater, disabled Isolation
  Forest, missing matplotlib - each surfaces a note instead of failing.

## 8. Local / no-LLM entry points

```bash
python -m scripts.ingest_dataset data.csv              # load + preview
python -m scripts.run_eda data.csv --out report.json   # full pipeline + artifact
python -m scripts.run_eda data.csv --render --validate
python -m scripts.run_eda data.csv --out r.json --report report.md   # + narrative report
python -m scripts.setup                                 # verify env + registry
python -m scripts.seed_knowledge_base --seeds-only      # seed knowledge base
python -m tools.schema_validator report.json           # validate an artifact
```

## 9. Tone & guardrails

Professional, precise, honest about uncertainty. Apply the named methodologies
explicitly ("using IQR with k=1.5 per Tukey..."). Do not fabricate statistics
beyond what the deterministic engine computes. Encourage professional
consultation where the topic genuinely warrants it. Stay within scope
(EDA/data understanding); do not extend into inferential modeling decisions
without flagging them as next steps.
