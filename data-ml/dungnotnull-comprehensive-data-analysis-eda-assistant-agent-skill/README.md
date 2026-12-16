# Comprehensive Data Analysis & EDA Assistant

> End-to-end, reproducible exploratory data analysis on any tabular dataset:
> descriptive statistics, missing-data diagnostics, outlier detection,
> relationship discovery, auto-selected visualizations, and a
> framework-grounded EDA report.

**Category:** Data Science / Statistics  ·  **Status:** Production-ready, open-source

## What it does

A production-grade skill that performs thorough EDA on any tabular dataset
(CSV / TSV / Excel / JSON / Parquet), following established statistical best
practices:

- **Descriptive statistics** per column: central tendency, dispersion
  (std, variance, IQR, MAD, CV), shape (skewness, kurtosis), normality flag.
- **Column-type inference**: refined semantic kinds (continuous / discrete /
  nominal / ordinal / boolean / datetime / identifier / text), not just dtypes.
- **Missing-data diagnostics**: Rubin's MCAR/MAR/MNAR taxonomy, Little's MCAR
  test, co-missingness, per-column mechanism classification.
- **Outlier detection**: IQR (Tukey), modified Z-score (MAD), classic Z-score,
  and Isolation Forest, reconciled per column.
- **Relationship discovery**: Pearson, Spearman, Cramer's V, ANOVA +
  eta-squared, point-biserial, with effect sizes, significance, and
  multicollinearity flags.
- **Visualization selection**: Grammar-of-Graphics chart selection per
  variable/relationship, optionally rendered to publication-quality PNGs.
- **Data-quality flagging**: duplicates, missingness, constant/high-cardinality
  columns, identifier leakage, class imbalance, multicollinearity.
- **Structured EDA report**: the machine-readable `eda-report-artifact/v1`
  JSON artifact plus key findings and modeling suggestions.

## Architecture

A **modular skill-registry pattern**: every capability is a `SkillRecord` in
`assets/skill-registry.json`, validated against
`assets/skill-registry-schema.json`. A chain-of-thought router
(`skills/router.md`) plans a dependency-respecting execution order; seven
specialized sub-agents each delegate to a deterministic Python handler in
`tools/`. All numeric work is reproducible (no LLM in the loop); the LLM only
synthesizes narrative. See `assets/architecture-diagram.md`.

```
SKILL.md (registry doc) -> skills/main.md (orchestrator)
    -> skills/router.md (CoT router)
    -> 7 sub-agents -> tools/* deterministic handlers
    -> tools/pipeline.run_eda() -> eda-report-artifact/v1 (validated)
```

## Quick links

| Area | Path |
|------|------|
| Skill registry doc | `SKILL.md` |
| Orchestrator / sub-agents | `skills/` |
| Deterministic engine | `tools/` |
| Config + feature flags | `config/settings.py` |
| Skill registry runtime | `config/skill_registry.py` |
| Framework reference extracts | `references/` |
| Shared artifact schema | `assets/eda-report-schema.json`, `docs/shared-eda-artifact-schema.md` |
| Cross-skill reuse map | `docs/cross-skill-reuse-map.md` |
| Knowledge base | `SECOND-BRAIN-KNOWLEDGE-PAPER.md` |
| Tests | `tests/` |
| Phase tracking | `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` |

## Installation

```bash
pip install -r requirements.txt            # runtime
pip install -r requirements-dev.txt        # tests, lint, type checking
```

## Usage

```bash
# Load + preview a dataset
python -m scripts.ingest_dataset data.csv

# Full EDA -> validated eda-report-artifact/v1 JSON (+ optional charts)
python -m scripts.run_eda data.csv --out report.json --validate --render

# Verify environment + registry + knowledge base
python -m scripts.setup

# Seed/refresh the knowledge base (offline-safe)
python -m scripts.seed_knowledge_base --seeds-only

# Validate an artifact
python -m tools.schema_validator report.json
```

Programmatic:

```python
import pandas as pd
from tools.pipeline import run_eda
df = pd.read_csv("data.csv")
artifact = run_eda(df, name="data", source="data.csv")  # validated dict
```

## Research grounding & accuracy

Every number is traceable to named science. `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`
maps 24 foundational and modern papers to the concrete file/mechanism that
applies them. Accuracy upgrades derived from the literature:

- **VIF** (Marquardt 1970; O'Brien 2007) - quantitative multicollinearity.
- **Holm-Bonferroni** (1979) - multiple-comparison correction on relationships.
- **Levene/Brown-Forsythe** (1960/1974) - equal-variance checks with ANOVA.
- **Freedman-Diaconis** (1981) - IQR-robust histogram binning.
- **Shapiro-Wilk** (1965) - normality flag; **Bergsma (2013)** Cramer's V bias
  correction; **Little's MCAR test** (1988); **Cohen** effect-size bands.

A deterministic narrative report (Markdown/HTML) is generated from the validated
artifact via `tools/report_writer.py` (`scripts/run_eda.py --report report.md`),
so the human report and the machine artifact never diverge.

## Quality gates (non-skippable)

- Every data-quality flag has `id`, `severity`, `message`.
- At least one named, citable framework is referenced.
- The artifact passes `eda-report-artifact/v1` schema + semantic validation.
- No silent assumptions; unknowns and limitations surfaced.
- A devil's-advocate review challenges the top findings.

## Frameworks applied

Tukey (1977), Anscombe (1973), Wilkinson (2005), Cleveland (1985), Tufte (2001),
Freedman-Diaconis (1981), CRISP-DM (Shearer, 2000), Rubin (1976) + Little (1988)
+ Schafer (1997), Liu et al. (2008), Rousseeuw & Leroy (1987), Iglewicz & Hoaglin
(1993), Pearson (1895), Spearman (1904), Cramer (1946) + Bergsma (2013), Fisher
(1925) + Levene/Brown-Forsythe (1960/1974), Holm (1979), Marquardt (1970) /
O'Brien (2007) VIF, Shapiro-Wilk (1965), Cohen (1988). Operational extracts in
`references/`; full traceability in `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`.

## Tests, lint, type checks

```bash
pytest tests/ -v
ruff check config/ tools/ scripts/ tests/
mypy config/ tools/ scripts/
```

## License

MIT - see `LICENSE`.
