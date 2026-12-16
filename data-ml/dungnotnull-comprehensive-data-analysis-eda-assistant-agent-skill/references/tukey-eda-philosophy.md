# Tukey's Exploratory Data Analysis Philosophy

**Source:** J. W. Tukey (1977), *Exploratory Data Analysis*, Addison-Wesley.

## Operational principles (apply these in the skill)
1. **Look before you assume.** Always visualize distributions before fitting
   models; summaries hide what pictures reveal (cf. Anscombe's Quartet).
2. **Robust summaries over raw means.** Prefer median + IQR + MAD over mean +
   std when distributions are skewed or heavy-tailed; report both but lead
   with the robust view.
3. **Box-and-whisker (IQR) rule.** Flag values outside `[Q1 - 1.5*IQR,
   Q3 + 1.5*IQR]` as outlier candidates (k=3 for "far out"). Implemented in
   `tools/outlier_detection.iqr_outliers` (configurable via `EDA_IQR_MULTIPLIER`).
4. **Shape vocabulary.** Describe skewness and kurtosis in words, not just
   numbers (e.g., "right-skewed, heavy-tailed"), and tie them to modeling risk
   (heteroscedasticity, variance instability).
5. **Stem-and-leaf / histogram first.** For each continuous column, produce a
   histogram (or density) and inspect for multimodality, gaps, and rounding.
6. **Reveal, don't conclude.** EDA findings are hypotheses; the report must
   say so and defer confirmatory inference to a later phase.

## Check items the skill enforces
- [ ] Every numeric column has a histogram recommended.
- [ ] IQR outliers reported with bounds and counts.
- [ ] Robust (median/MAD) and classic (mean/std) summaries both present.
- [ ] Shape described qualitatively alongside skewness/kurtosis values.
