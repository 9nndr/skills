# RESEARCH-PAPER-KNOWLEDGE-BRAIN.md - Comprehensive Data Analysis & EDA Assistant

A curated, applied research knowledge base of 24 foundational and modern
scientific works underpinning this skill. Unlike a flat reading list, every
entry below carries an explicit **"Applied in this project"** mapping to the
concrete file and mechanism that operationalizes it, so the engine's numbers are
traceable to named science rather than generic reasoning.

> **Sourcing note:** Titles, years, and venues reflect general subject-matter
> knowledge. Before relying on any citation in a formal deliverable, verify the
> exact bibliographic details against a live database. The *application* of each
> method here is real and tested in `tools/`.

## A. Foundational EDA & visualization

### 1. J. W. Tukey (1977). *Exploratory Data Analysis.* Addison-Wesley.
- **Key finding:** Summaries hide what pictures reveal; robust summaries
  (median/IQR/MAD) and the box-and-whisker (IQR) rule reveal shape and
  outliers without distributional assumptions.
- **Applied in this project:** `tools/statistical_engine.py` (median, IQR, MAD,
  skew/kurt), `tools/outlier_detection.iqr_outliers` (k=1.5),
  `references/tukey-eda-philosophy.md`, FRAMEWORKS_CITED.

### 2. F. J. Anscombe (1973). *Graphs in Statistical Analysis.* The American
Statistician 27(1).
- **Key finding:** Anscombe's Quartet - four datasets with identical summary
  statistics but wildly different distributions/relationships. Visualization is
  mandatory, not optional.
- **Applied in this project:** `tools/visualization_selector.recommend_bivariate_chart`
  (scatter for numeric x numeric with trend), and an explicit scatter-vs-summary
  cross-check warning in `references/grammar-of-graphics-chart-selection.md`.

### 3. L. Wilkinson (2005). *The Grammar of Graphics* (2nd ed.). Springer.
- **Key finding:** Charts decompose into aesthetics, geometries, scales,
  coordinates, and facets; principled selection beats ad-hoc choices.
- **Applied in this project:** `tools/visualization_selector.build_chart_catalog`
  (kind-based univariate/bivariate/multivariate selection with rationale),
  `references/grammar-of-graphics-chart-selection.md`, FRAMEWORKS_CITED.

### 4. W. S. Cleveland (1985). *The Elements of Graphing Data.* Wadsworth.
- **Key finding:** Perceptual encoding accuracy (position > length > angle >
  color); order categorical bars by frequency; avoid chartjunk.
- **Applied in this project:** chart-selection rationale and the bar/frequency
  ordering rule in `references/grammar-of-graphics-chart-selection.md`.

### 5. E. R. Tufte (2001). *The Visual Display of Quantitative Information.*
Graphics Press.
- **Key finding:** Maximize the data-ink ratio; minimize non-data pixels.
- **Applied in this project:** rendering defaults in
  `tools/visualization_selector.render_charts` (clean axes, tight layout, no
  grid chartjunk) and the data-ink rule in the references.

### 6. D. Freedman & P. Diaconis (1981). *On the Histogram as a Density
Estimator: L2 Theory.* Zeitschrift f. Wahrscheinlichkeitstheorie 57(5).
- **Key finding:** The Freedman-Diaconis rule `bin_width = 2*IQR/n^(1/3)`
  gives an assumption-light, IQR-robust histogram bin count that adapts to
  spread and sample size better than fixed bins.
- **Applied in this project:** `tools/visualization_selector` recommends a
  Freedman-Diaconis bin count for histograms (`fd_bins`), with the value
  written into the chart encoding so renders and advice agree.

## B. Descriptive statistics & distribution shape

### 7. K. Pearson (1895). *Notes on Regression and Inheritance.* Proc. Royal
Society.
- **Key finding:** The product-moment correlation coefficient r as a measure of
  linear association, with its distributional theory.
- **Applied in this project:** `tools/relationship_tests.pearson_test` (r,
  Fisher-z 95% CI, strength band), test-selection table.

### 8. C. Spearman (1904). *The Proof and Measurement of Association Between
Two Things.* American Journal of Psychology.
- **Key finding:** Rank correlation rho measures monotonic association and is
  robust to outliers and non-linear-but-monotonic relationships.
- **Applied in this project:** `tools/relationship_tests.spearman_test`, used as
  the monotonic cross-check against Pearson (an Anscombe-style guard).

### 9. R. A. Fisher (1925). *Statistical Methods for Research Workers.* Oliver
& Boyd.
- **Key finding:** ANOVA decomposes variance between/within groups; the F-test
  and significance-testing framework.
- **Applied in this project:** `tools/relationship_tests.anova_test` (F, p,
  eta-squared = SS_between/SS_total), test-selection table.

### 10. H. Cramer (1946). *Mathematical Methods of Statistics.* Princeton
University Press.
- **Key finding:** Cramer's V normalizes the chi-square statistic to [0,1] for
  categorical association.
- **Applied in this project:** `tools/relationship_tests.cramers_v` with the
  Bergsma bias correction (entry 13).

### 11. J. Cohen (1988). *Statistical Power Analysis for the Behavioral
Sciences.* Lawrence Erlbaum.
- **Key finding:** Standardized effect-size bands (small/medium/large) for r, d,
  and eta-squared; significance alone is insufficient.
- **Applied in this project:** `references/effect-size-conventions.md` and the
  strength bands in `tools/relationship_tests._effect_strength` and
  `tools/relationship_tests._fisher_z_ci`, FRAMEWORKS_CITED.

### 12. S. S. Shapiro & M. B. Wilk (1965). *An Analysis of Variance Test for
Normality (Complete Samples).* Biometrika 52(3/4).
- **Key finding:** The Shapiro-Wilk test is a powerful omnibus test of
  normality for small-to-moderate samples.
- **Applied in this project:** the `normality` block in
  `tools/statistical_engine.describe_numeric` (Shapiro-Wilk for 3-5000 samples,
  with statistic, p-value, and reject-at-alpha flag).

## C. Association, bias correction & multiple comparisons

### 13. W. Bergsma (2013). *A Bias-Correction for Cramer's V and Tschuprow's
T.* Journal of the Korean Statistical Society 42(3).
- **Key finding:** The standard Cramer's V is upward-biased for small samples;
  the Bergsma correction yields a nearly unbiased estimator.
- **Applied in this project:** the corrected phi2 and r_corr/k_corr terms in
  `tools/relationship_tests.cramers_v`.

### 14. C. E. Bonferroni (1936). *Teoria statistica delle classi e calcolo
delle probabilita.* Pubblicazioni del R Istituto Superiore di Scienze.
- **Key finding:** Testing k hypotheses at level alpha/k controls the
  family-wise error rate.
- **Applied in this project:** Bonferroni correction over the number of tests
  in `tools/missing_data.classify_missingness_mechanism`.

### 15. S. Holm (1979). *A Simple Sequentially Rejective Multiple Test
Procedure.* Scandinavian Journal of Statistics 6(2).
- **Key finding:** The Holm-Bonferroni step-down procedure is uniformly more
  powerful than Bonferroni while still controlling the family-wise error rate.
- **Applied in this project:** `tools/relationship_tests.holm_bonferroni`
  correction applied to pairwise relationship p-values, exposed in the
  relationship report so "significant" claims survive multiple-comparison
  scrutiny.

### 16. H. Levene (1960) / M. B. Brown & A. B. Forsythe (1974). *Robust Tests
for the Equality of Variances.* JASA / Annals of Math. Stat.
- **Key finding:** ANOVA assumes equal group variances; Levene's test (and the
  Brown-Forsythe median variant) detects heteroscedasticity that violates it.
- **Applied in this project:** `tools/relationship_tests.levene_test` run
  alongside ANOVA, with a heteroscedasticity warning surfaced in the
  relationship entry so the user knows when to prefer Welch/non-parametric
  alternatives.

## D. Missing data

### 17. D. B. Rubin (1976). *Inference and Missing Data.* Biometrika 63(3).
- **Key finding:** The MCAR / MAR / MNAR taxonomy that determines which
  missing-data methods are valid.
- **Applied in this project:** `tools/missing_data.classify_missingness_mechanism`
  and `references/missing-data-taxonomy-rubin.md`, FRAMEWORKS_CITED. MNAR is
  never confirmed from data (always a caveat).

### 18. R. J. A. Little (1988). *A Test of Missing Completely at Random for
Multivariate Data with Missing Values.* JASA 83(404).
- **Key finding:** A chi-square test (sum of pattern-wise Mahalanobis-like
  distances) for the MCAR null hypothesis.
- **Applied in this project:** `tools/missing_data.little_mcar_test` (chi-square
  statistic, dof = sum(|O_g|) - p, p-value, decision).

### 19. J. L. Schafer (1997). *Analysis of Incomplete Multivariate Data.*
Chapman & Hall.
- **Key finding:** Multiple imputation is the recommended MAR-aware strategy;
  complete-case analysis can be severely biased under MAR.
- **Applied in this project:** the recommendation logic in
  `tools/missing_data._missing_recommendation` (prefer multiple imputation when
  Little rejects MCAR).

## E. Outliers & robustness

### 20. P. J. Rousseeuw & A. M. Leroy (1987). *Robust Regression and Outlier
Detection.* Wiley.
- **Key finding:** Robust scale estimators (MAD) resist the masking effect that
  breaks mean/std-based outlier rules.
- **Applied in this project:** `tools/outlier_detection.modified_zscore_outliers`
  (MAD-based, threshold 3.5) and `references/outlier-methods.md`.

### 21. F. T. Liu, K. M. Ting & Z.-H. Zhou (2008). *Isolation Forest.* IEEE
ICDM.
- **Key finding:** Anomalies are isolated closer to the root by random
  partitions; a model-based detector that needs no distance/clean training set.
- **Applied in this project:** `tools/outlier_detection.isolation_forest_outliers`
  (feature-flagged, graceful degradation), FRAMEWORKS_CITED.

### 22. B. Iglewicz & D. C. Hoaglin (1993). *How to Detect and Handle Outliers.*
ASQC Basic References in Quality Control.
- **Key finding:** The modified Z-score `0.6745*(x-median)/MAD` with threshold
  3.5 is the recommended robust univariate outlier rule.
- **Applied in this project:** the MAD constant and default threshold in
  `tools/outlier_detection.modified_zscore_outliers`.

## F. Multicollinearity, workflow & reproducibility

### 23. D. W. Marquardt (1970) / R. M. O'Brien (2007). *Generalized Inverses /
A Caution Regarding Rules of Thumb for Variance Inflation Factors.*
Technometrics / Quality & Quantity.
- **Key finding:** The Variance Inflation Factor VIF_j = 1/(1-R_j^2)
  quantifies how much a predictor's variance is inflated by correlation with
  other predictors; VIF > 5-10 flags problematic multicollinearity.
- **Applied in this project:** `tools/relationship_tests.variance_inflation_factors`
  computes per-numeric-column VIF and surfaces VIF >= 5 as quantitative
  multicollinearity flags (in addition to the correlation-based heuristic).

### 24. C. Shearer (2000). *The CRISP-DM Model: The New Blueprint for Data
Mining.* Journal of Data Warehousing 5(4).
- **Key finding:** A standard industry workflow whose *Data Understanding*
  phase is exactly EDA's scope; understanding must precede modeling.
- **Applied in this project:** the scope boundary and checklist in
  `references/crisp-dm-data-understanding-checklist.md`,
  `tools/data_quality.py` flag framing, and FRAMEWORKS_CITED.

## How this knowledge base is used

1. **`references/` operationalize** each cluster (A-F) into concrete checklists.
2. **`tools/` implement** the methods above as deterministic, tested handlers.
3. **`RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` is the traceability map**: every
   number the engine produces can be traced back to a named method here.
4. The knowledge base is *self-improving* via `tools/knowledge_updater.py`
   (offline-safe; appends dated, scored, deduplicated entries to
   `SECOND-BRAIN-KNOWLEDGE-PAPER.md`).
5. `FRAMEWORKS_CITED` in `tools/pipeline.py` is extended to include the papers
   whose methods are actively computed (Tukey, Wilkinson, CRISP-DM, Rubin/Little,
   Liu et al., Cohen, Pearson/Spearman, Cramer/Bergsma, Fisher, Holm, Levene,
   Freedman-Diaconis, Marquardt/O'Brien VIF), so every artifact cites its
   scientific basis.

## Evidence hierarchy enforced
Systematic Review > Meta-Analysis > RCT/Benchmark > Cohort/Case Study > Expert
Opinion > Blog. The methods above are from books/peer-reviewed venues (top
tiers); the skill prefers the highest available tier for any external claim.
