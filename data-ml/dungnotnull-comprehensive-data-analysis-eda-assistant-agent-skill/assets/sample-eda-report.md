# EDA Report - mixed_customers

- Generated: 2026-08-03  Source: D:\agent-skills-idea-bundle\comprehensive-data-analysis\assets\sample-datasets\mixed_customers.csv  Shape: 120 rows x 7 columns  Duplicates: 0
- Confidence: **high**

## Executive summary

- Dataset has 120 rows and 7 columns.
- 3 data-quality warning(s): Column 'customer_id' looks like a high-uniqueness identifier (uniqueness=1.00); exclude from modeling to avoid leakage.; Column 'age' shows class imbalance (min/max ratio=0.167); use stratified sampling / re-weighting.; Column 'city' shows class imbalance (min/max ratio=0.159); use stratified sampling / re-weighting.
- Overall missingness is 0.83%.
- Outliers detected via IQR in: income (2 IQR), score (1 IQR).
- Strongest relationship: income|score (pearson, effect=-0.072, weak).

### Descriptive statistics

| Column | Kind | Missing % | Mean | Median | Std | IQR | Skew | Kurtosis |
|---|---|---|---|---|---|---|---|---|
| customer_id | identifier | 0.000 | - | - | - | - | nunique=120 | mode=None |
| age | numeric_discrete | 0.000 | 45.475 | 46.000 | 15.777 | 28.000 | -0.091 | -1.260 |
| income | numeric_continuous | 0.058 | 59195.395 | 55391.550 | 34586.203 | 18112.752 | 6.085 | 41.237 |
| score | numeric_continuous | 0.000 | 75.586 | 76.360 | 11.664 | 16.802 | -0.146 | -0.124 |
| city | categorical | 0.000 | - | - | - | - | nunique=4 | mode=NY |
| active | boolean | 0.000 | 0.550 | 1.000 | 0.500 | 1.000 | -0.204 | -1.992 |
| joined | datetime | 0.000 | - | - | - | - | nunique=n/a | mode=None |

### Missing-data diagnostics (Rubin 1976; Little 1988)

- Overall missingness: 0.008 (7 cells).
- Little's MCAR test: decision=`fail_to_reject_mcar`, statistic=3.284, dof=3, p=0.350.
- Per-column mechanism:
  - `income`: MCAR (missing=0.058333333333333334). MNAR cannot be excluded from observed data alone; confirm with domain knowledge or a sensitivity analysis.
- Little's MCAR test does not reject MCAR; complete-case analysis may be acceptable if missingness is low.
- Always consider MNAR via domain knowledge; run a sensitivity analysis when missingness is substantive.

### Outliers (Tukey IQR; Iglewicz-Hoaglin MAD; Liu et al. Isolation Forest)

- `age`: IQR=0 outliers, MAD=0, agreement=n/a.
- `income`: IQR=2 outliers, MAD=2, agreement=1.000.
- `score`: IQR=1 outliers, MAD=0, agreement=0.000.
- Isolation Forest: 6 anomalies (0.050%).

### Relationships (Pearson/Spearman/Cramer's V/ANOVA; Cohen effect sizes)

- `income|score` (pearson, effect=-0.072, weak, p=0.452, Holm-adj p=1.000).
- `age|score` (pearson, effect=0.042, weak, p=0.647, Holm-adj p=1.000).
- `age|income` (pearson, effect=-0.041, weak, p=0.667, Holm-adj p=1.000).
- `age|city` (anova, effect=0.040, weak, p=0.189, Holm-adj p=1.000).
- `income|active` (point_biserial, effect=-0.036, weak, p=0.707, Holm-adj p=1.000).
- `score|city` (anova, effect=0.034, weak, p=0.265, Holm-adj p=1.000).
- `age|active` (point_biserial, effect=-0.027, weak, p=0.770, Holm-adj p=1.000).
- `score|active` (point_biserial, effect=0.002, weak, p=0.979, Holm-adj p=1.000).
- Next: Categorical associations present; encode carefully and watch rare-category leakage.
- Next: Validate discovered relationships on a held-out sample before trusting them for modeling.

### Visualization catalog (Grammar of Graphics)

- Univariate charts: 7 recommended.
- Multivariate: correlation_heatmap, pair_plot, top_relationship_focus.

### Data-quality flags (CRISP-DM data understanding)

- **[warning]** `identifier_leakage_risk` (customer_id): Column 'customer_id' looks like a high-uniqueness identifier (uniqueness=1.00); exclude from modeling to avoid leakage.
- **[warning]** `class_imbalance` (age): Column 'age' shows class imbalance (min/max ratio=0.167); use stratified sampling / re-weighting.
- **[warning]** `class_imbalance` (city): Column 'city' shows class imbalance (min/max ratio=0.159); use stratified sampling / re-weighting.
- **[info]** `some_missing` (income): Column 'income' has 5.8% missing values.

### Modeling suggestions (next steps)

- **[high]** Drop identifier columns before modeling to prevent leakage. - High-uniqueness identifiers memorize rows rather than generalizing.
- **[medium]** Use stratified sampling and consider re-weighting or resampling for imbalanced targets. - Detected class imbalance in age, city.
- **[high]** Split data before any feature engineering to avoid leakage; validate discovered relationships on a holdout. - CRISP-DM data-understanding best practice: separate understanding from modeling.

### Frameworks cited

- Tukey's Exploratory Data Analysis (1977)
- Anscombe (1973) - graphs complement statistics
- Grammar of Graphics (Wilkinson, 2005)
- Cleveland (1985) - perceptual graphing principles
- Freedman-Diaconis histogram rule (1981)
- CRISP-DM data understanding phase (Shearer, 2000)
- Missing data taxonomy (Rubin, 1976) + Little's MCAR test (1988)
- Isolation Forest (Liu, Ting & Zhou, 2008)
- Effect size conventions (Cohen, 1988)
- Pearson (1895) / Spearman (1904) correlation
- Cramer's V (1946) with Bergsma bias correction (2013)
- ANOVA (Fisher, 1925) + Levene/Brown-Forsythe (1960/1974)
- Holm-Bonferroni multiple-comparison correction (1979)
- Variance Inflation Factor (Marquardt, 1970; O'Brien, 2007)
- Shapiro-Wilk normality test (1965)

### Machine-readable artifact

A valid `eda-report-artifact/v1` JSON block accompanies this report (see the skill output / `assets/sample-eda-artifact.json`).
