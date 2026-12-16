# PROJECT-detail.md - Comprehensive Data Analysis & EDA Assistant

## 1. Problem Statement

A skill that performs thorough, reproducible exploratory data analysis on any
tabular dataset: descriptive statistics, distribution/shape analysis,
correlation/relationship discovery, outlier detection, missing-data
diagnostics, and publication-quality visualizations, following established
statistical best practices. All numeric work is deterministic (pandas/scipy/
scikit-learn); the LLM only synthesizes narrative, so results are auditable and
reproducible across runs.

## 2. Target Users

- **Data scientists / analysts** profiling a new dataset before modeling.
- **ML engineers** checking data quality, leakage, and imbalance pre-training.
- **Students / educators** learning principled EDA (Tukey, CRISP-DM).
- **Domain practitioners** (research, finance, health, ops) who need a
  structured, framework-grounded data-understanding pass.
- **Downstream skills** in the `data-science` cluster that consume the
  machine-readable `eda-report-artifact/v1` (see `docs/cross-skill-reuse-map.md`).

## 3. Functional Specification

### 3.1 Core Capabilities

- Compute full descriptive statistics (central tendency, dispersion, skewness,
  kurtosis, CV, normality flag) per column.
- Infer refined semantic column kinds (continuous / discrete / nominal /
  ordinal / boolean / datetime / identifier / text) - not just pandas dtypes.
- Detect and characterize missing data (MCAR/MAR/MNAR heuristics + Little's
  MCAR test + co-missingness + per-column mechanism classification).
- Identify outliers using IQR, modified Z-score (MAD), classic Z-score, and
  Isolation Forest, reconciled per column.
- Perform univariate, bivariate, and multivariate exploration.
- Auto-select appropriate chart types per variable kind (Tukey/Grammar of
  Graphics) and optionally render publication-quality figures.
- Run correlation and association tests (Pearson, Spearman, Cramer's V, ANOVA
  + eta-squared, point-biserial) with effect sizes and significance.
- Generate a structured EDA report (`eda-report-artifact/v1`) with key findings
  and next-step modeling suggestions.
- Flag data quality issues (duplicates, leakage risk, class imbalance,
  constant/high-cardinality columns, multicollinearity).

### 3.2 Key Methodologies & Frameworks Applied

- **Tukey's Exploratory Data Analysis (1977)** - shape, IQR outliers, robust summaries.
- **Grammar of Graphics (Wilkinson, 2005)** - principled chart selection.
- **CRISP-DM data understanding phase (Shearer, 2000)** - checklist grounding.
- **Box-and-whisker / IQR outlier detection (Tukey).**
- **Missing data taxonomy (Rubin, 1976) + Little's MCAR test (1988).**
- **Isolation Forest (Liu, Ting & Zhou, 2008)** - model-based outliers.
- **Effect-size reporting conventions (Cohen, 1988).**

Each framework is operationalized as concrete instructions/checklists in
`references/` (one file per framework) and bound to the Python handlers in
`tools/`. The skill registry (`assets/skill-registry.json`) records inputs/
outputs JSON schemas and quality gates per capability.

### 3.3 Expected Input

A tabular dataset provided as: a file path (CSV/TSV/Excel/JSON/Parquet), inline
rows, or an uploaded file. Optionally a friendly `name`, `source`/provenance,
and a `focus` (e.g., "outliers", "missingness", a target column). Examples:

- "Run EDA on `customers.csv`."
- "Profile this Excel file and check for missing data and outliers."
- "What correlates with `income` in this dataset?"
- "Do a full exploratory analysis and flag data-quality issues."

### 3.4 Expected Output Format

1. **Narrative report** (per `skills/main.md`): executive summary, descriptive
   statistics, missing-data diagnostics, outliers, relationships, visualization
   catalog, data-quality flags, modeling suggestions, frameworks cited.
2. **Machine-readable artifact** conforming to `assets/eda-report-schema.json`
   (`eda-report-artifact/v1`): validated by `tools/schema_validator.py`.

### 3.5 Architecture (skill-registry pattern)

- `SKILL.md` - skill registry documentation (registration/resolution/execution/
  validation + input/output JSON schemas).
- `config/skill_registry.py` - runtime registry with dependency-respecting
  execution ordering.
- `skills/` - orchestrator + chain-of-thought router + 7 specialized sub-agents.
- `tools/` - deterministic execution handlers + hooks + event bus + schema
  validator + knowledge updater.
- `config/settings.py` - type-safe config (env vars, LLM params, statistical
  thresholds, feature flags).
- `scripts/` - ingest, run_eda, setup, seed_knowledge_base.
- `references/`, `assets/`, `docs/` - grounding, schemas, diagrams, reuse map.

## 4. Out of Scope / Guardrails

- EDA / data understanding only: no model training, selection, or evaluation
  inside the skill (reported as next-step suggestions).
- Remain factual; do not fabricate statistics beyond the deterministic engine.
- Apply named methodologies explicitly; do not present one contested view as
  settled fact.
- MNAR is never confirmed from observed data; always flagged as a caveat
  requiring domain knowledge.
- Encourage professional consultation where the topic genuinely warrants it.

## 5. Knowledge Base Dependency

This skill's reasoning quality depends on the research foundations catalogued in
`SECOND-BRAIN-KNOWLEDGE-PAPER.md` and operationalized in `references/`. The
knowledge base is self-improving via `tools/knowledge_updater.py` (offline-safe;
graceful degradation when crawlers/network are unavailable).

## 6. Success Criteria

- Output correctly applies the named methodologies rather than generic reasoning.
- Output is well-structured, reproducible, and consistent across repeated runs.
- The artifact passes `eda-report-artifact/v1` schema + semantic validation.
- Domain-appropriate guardrails/disclaimers are respected in every response.
- Test prompts (see `tests/test-scenarios.md`) produce outputs a
  subject-matter-competent reviewer would rate as sound.
- `pytest`, `ruff`, and `mypy` all pass on the codebase.
