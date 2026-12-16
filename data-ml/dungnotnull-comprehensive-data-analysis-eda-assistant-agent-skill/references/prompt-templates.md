# Prompt Templates for EDA Synthesis

Reusable base templates the LLM synthesis step grounds on. Keep the
deterministic numbers from `tools/pipeline.run_eda` verbatim; only the
narrative around them is LLM-generated.

## Executive summary template
> The dataset `<name>` has `<n_rows>` rows and `<n_columns>` columns
> (`<duplicate_rows>` duplicates). Overall missingness is `<pct>%`; Little's
> MCAR test `<decision>`. The most important findings are: (1) ..., (2) ...,
> (3) .... Confidence: `<high|medium|low>`.

## Per-column numeric template
> `<col>` (kind=`<kind>`): mean=`<m>`, median=`<med>`, std=`<s>`, IQR=`<i>`,
> skew=`<sk>` (`<shape-word>`), kurtosis=`<k>`. IQR outliers: `<n>`.
> Normality: `<reject|not>` at alpha=`<a>` (Shapiro-Wilk).

## Per-column categorical template
> `<col>` (kind=`<kind>`): `<nunique>` categories, cardinality=`<band>`,
> mode=`<mode>` (`<freq>` / `<pct>`). Imbalance ratio=`<r>`.

## Relationship template
> Strongest relationship: `<a>` vs `<b>` (`<test>`, effect=`<es>`
> (`<strength>`), p=`<p>`). Multicollinearity risk: `<yes|no>`.

## Modeling-suggestion template
> - **<priority>** <suggestion> - <rationale>.

## Tone rules
- Name the framework for each choice ("using IQR with k=1.5 per Tukey...").
- Never invent numbers; quote the artifact. If a value is null/unavailable,
  say so.
- End with the machine-readable `eda-report-artifact/v1` block.
