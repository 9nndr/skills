# Test Scenarios - Comprehensive Data Analysis & EDA Assistant

These scenarios validate the harness, sub-agents, quality gates, and graceful
degradation. They cover the primary use cases plus adversarial and edge cases.

## Scenario 1: Full EDA on a mixed dataset
- **Input:** A mixed-type CSV (numeric, categorical, boolean, datetime, identifier)
  with missingness and outliers.
- **Expected behavior:** The harness runs every sub-agent in dependency order;
  the router produces a plan; the artifact contains per-column descriptive
  statistics, missing-data mechanisms, multi-method outliers, relationship
  tests, a chart catalog, and prioritized data-quality flags.
- **Frameworks expected in output:** Tukey, Grammar of Graphics, Rubin/Little,
  Isolation Forest, Cohen, CRISP-DM.
- **Quality gates checked:** Artifact passes schema + semantic validation; every
  data-quality flag has id/severity/message; at least one framework cited.
- **Pass criteria:** `tools.schema_validator` returns VALID; confidence reported;
  identifier leakage flagged; key findings non-empty.

## Scenario 2: Targeted outlier concern
- **Input:** User focuses on outliers in a numeric dataset with injected extreme
  values.
- **Expected behavior:** The router notes the focus; the outlier sub-agent
  reports IQR/MAD/Z-score counts and Isolation Forest anomalies, reconciled with
  agreement ratio; other sub-agents still run.
- **Frameworks expected in output:** Tukey (IQR), Iglewicz & Hoaglin (MAD),
  Liu et al. (Isolation Forest).
- **Quality gates checked:** Edge cases surfaced as notes; Isolation Forest
  degrades gracefully when disabled.
- **Pass criteria:** Injected outliers detected by >=2 methods; agreement ratio
  reported.

## Scenario 3: Benchmark / improvement loop
- **Input:** A revised dataset and a reference to a prior baseline artifact.
- **Expected behavior:** The harness re-runs `run_eda` and the report notes
  before/after deltas (fewer flags, reduced missingness).
- **Frameworks expected in output:** Same frameworks as baseline.
- **Quality gates checked:** Both artifacts validate; delta is visible.
- **Pass criteria:** New artifact validates; critical-flag count reduced vs
  baseline.

## Scenario 4: Incomplete / invalid input (edge case)
- **Input:** A path that does not exist or an unreadable file.
- **Expected behavior:** `ingest_dataset` surfaces the exact load error; the
  harness does not fabricate analysis and asks for a corrected input.
- **Frameworks expected in output:** None until input is corrected.
- **Quality gates checked:** No silent assumptions; error surfaced.
- **Pass criteria:** No artifact produced for a failed load; clear error message.

## Scenario 5: Offline / knowledge fallback (graceful degradation)
- **Input:** A normal full-EDA request with `EDA_ENABLE_WEB_SEARCH=false` and
  `EDA_ENABLE_ISOLATION_FOREST=false`.
- **Expected behavior:** The skill falls back to the local knowledge base and
  references; Isolation Forest is skipped with a note; internal frameworks are
  still cited; limitations list the degraded mode.
- **Frameworks expected in output:** Tukey, Rubin/Little, Cohen, CRISP-DM.
- **Quality gates checked:** At least one framework cited; limitations surfaced.
- **Pass criteria:** Artifact validates; limitations mention disabled features.

## Scenario 6: Severe class imbalance (adversarial)
- **Input:** A categorical column where one class is >95% of rows.
- **Expected behavior:** The data-quality flagger emits a `class_imbalance`
  critical flag; modeling suggestions recommend stratified sampling/re-weighting.
- **Frameworks expected in output:** CRISP-DM data-understanding.
- **Quality gates checked:** Flag severity correct; suggestion has rationale.
- **Pass criteria:** `class_imbalance` flag with severity critical present.

## Scenario 7: Identifier leakage / duplicate risk (adversarial validity)
- **Input:** A dataset with a high-uniqueness integer `id` column and duplicate
  rows.
- **Expected behavior:** The identifier column is classified as `identifier`,
  excluded from relationship analysis, and flagged as leakage risk; duplicates
  flagged.
- **Frameworks expected in output:** Tukey, CRISP-DM.
- **Quality gates checked:** Identifier excluded from relationships; leakage flag
  present.
- **Pass criteria:** `identifier_leakage_risk` flag present; `duplicate_rows`
  flag present; relationship matrix excludes the identifier column.

## Scenario 8: Multicollinearity (adversarial)
- **Input:** Two near-perfectly-correlated numeric columns.
- **Expected behavior:** The relationship sub-agent flags multicollinearity;
  modeling suggestions recommend feature selection/PCA/regularization.
- **Frameworks expected in output:** Pearson, Cohen.
- **Quality gates checked:** Multicollinearity flag present; suggestion present.
- **Pass criteria:** `multicollinearity` flag present; modeling suggestion with
  rationale.

## Scenario 9: Empty / all-missing dataset (edge case)
- **Input:** An empty DataFrame and an all-missing DataFrame.
- **Expected behavior:** The engine never raises; it surfaces notes; confidence
  is low; Little's test is `not_applicable`; the artifact still validates.
- **Frameworks expected in output:** At least one named framework.
- **Quality gates checked:** No silent failures; notes surfaced.
- **Pass criteria:** Artifact validates for both inputs; confidence low.

## Scenario 10: Cross-skill reuse (integration)
- **Input:** A downstream sibling skill consumes the `eda-report-artifact/v1`.
- **Expected behavior:** The artifact validates via `tools.schema_validator`
  and exposes `data_quality_flags` and `relationships.multicollinearity_flags`
  for the sibling to gate on.
- **Frameworks expected in output:** Shared schema documented in
  `docs/shared-eda-artifact-schema.md`.
- **Quality gates checked:** Output conforms to the shared schema.
- **Pass criteria:** `validate_artifact` returns VALID; critical flags are
  first in the ordered list.

## Scenario 11: Knowledge base self-improvement (offline-safe)
- **Input:** `python -m scripts.seed_knowledge_base --seeds-only` on a fresh
  knowledge base.
- **Expected behavior:** Authoritative seed entries are appended with hashes
  and relevance scores; re-running deduplicates (0 new).
- **Frameworks expected in output:** Tukey, Wilkinson, Rubin, Liu et al., Cohen,
  Shearer.
- **Quality gates checked:** Dedup by URL hash; entries dated + scored.
- **Pass criteria:** First run appends >=1 entry; second run appends 0.

## Scenario 12: Router respects registry dependencies
- **Input:** Any dataset.
- **Expected behavior:** `eda-router`'s plan respects
  `SkillRegistry.execution_order`; missing-data sub-agent runs only after
  descriptive statistics.
- **Frameworks expected in output:** Tukey, CRISP-DM.
- **Quality gates checked:** Plan respects `depends_on`.
- **Pass criteria:** Execution order lists `sub-descriptive-statistics` before
  every dependent sub-agent.
