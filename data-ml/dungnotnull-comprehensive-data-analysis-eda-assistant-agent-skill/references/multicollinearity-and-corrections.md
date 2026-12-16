# Multicollinearity, Multiple Comparisons & Distribution-Aware Binning

Operational reference for the research-grounded accuracy upgrades (Phase 7).
Each method cites its source (see `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` for the
full traceability map) and names the implementing handler.

## 1. Variance Inflation Factor (VIF) - multicollinearity
**Sources:** Marquardt (1970); O'Brien (2007).
**Formula:** `VIF_j = 1 / (1 - R_j^2)`, where `R_j^2` is from regressing column
`j` on the other numeric columns.
**Bands:** VIF < 5 ok; 5-10 moderate; >= 10 severe.
**Implemented in:** `tools/relationship_tests.variance_inflation_factors`;
flagged via `tools/data_quality.flag_multicollinearity` (`vif_multicollinearity`
flags, severity = critical for severe).
**Rule:** VIF complements the correlation-heuristic flag by quantifying how much
a predictor's variance is inflated by *all* other predictors jointly (a column
can have no single strong pairwise correlation yet still have high VIF).

## 2. Holm-Bonferroni correction - multiple comparisons
**Source:** Holm (1979).
**Procedure:** Sort p-values ascending; for rank `k` of `m`, compare
`p_(k)` to `alpha/(m-k+1)`; reject until the first non-rejection, then stop.
Enforce monotone non-decreasing adjusted p-values.
**Implemented in:** `tools/relationship_tests.holm_bonferroni`; applied to all
pairwise relationship p-values; results in `holm_significant_relationships` and
per-entry `holm_adjusted_p` / `reject_holm`.
**Rule:** Use Holm-corrected significance (not raw p) when claiming a
relationship is "significant" across many pairwise tests; it controls the
family-wise error rate while being more powerful than Bonferroni.

## 3. Levene / Brown-Forsythe - equal-variance check for ANOVA
**Sources:** Levene (1960); Brown & Forsythe (1974).
**Procedure:** Test equality of group variances; the Brown-Forsythe variant uses
the group median (robust to non-normality). `heteroscedastic` when p < 0.05.
**Implemented in:** `tools/relationship_tests.levene_test`; run alongside every
ANOVA pair; surfaced in `relationships.levene_results`.
**Rule:** If Levene rejects equal variances, prefer Welch's ANOVA or a
non-parametric alternative (Kruskal-Wallis) and treat the eta-squared effect
size with caution.

## 4. Freedman-Diaconis histogram binning
**Source:** Freedman & Diaconis (1981).
**Formula:** `bin_width = 2 * IQR / n^(1/3)`; `nbins = ceil(range / bin_width)`.
**Implemented in:** `tools/visualization_selector.freedman_diaconis_bins`;
written into histogram `encoding.bins` / `encoding.bins_method` and used by the
renderer.
**Rule:** Prefer the FD bin count over fixed/"auto" bins for skewed or
heavy-tailed continuous variables; it adapts to spread and sample size and is
robust to outliers (uses IQR). Fall back to "auto" when IQR is zero.

## Cite rule
When any of these methods influences a finding, name the source explicitly
("VIF=12.4 per Marquardt 1970 / O'Brien 2007 ..."; "Holm-adjusted p=0.21, not
significant after multiple-comparison correction (Holm 1979)").
