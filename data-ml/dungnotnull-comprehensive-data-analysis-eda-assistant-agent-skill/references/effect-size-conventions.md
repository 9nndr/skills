# Effect-Size Conventions (Cohen)

**Source:** J. Cohen (1988), *Statistical Power Analysis for the Behavioral
Sciences*, Lawrence Erlbaum.

## Strength bands used by the skill
- **Correlation (r / rho / point-biserial):**
  - weak: |r| < 0.4 (moderate threshold, configurable `EDA_CORR_MODERATE`)
  - moderate: 0.4 <= |r| < 0.7
  - strong: |r| >= 0.7 (configurable `EDA_CORR_STRONG`)
- **Cramer's V:** weak < 0.3, moderate 0.3-0.5, strong >= 0.5.
- **ANOVA eta-squared:** weak < 0.06, moderate 0.06-0.14, strong >= 0.14.
- **Multicollinearity flag:** |r| >= strong threshold among numeric pairs.

## Reporting rule
Every reported relationship includes: test, statistic, effect size, p-value,
and the strength band above. The band is derived from the same thresholds the
Python tools use (`config.settings.StatisticalThresholds`), so the sub-agent
prose and the machine artifact always agree.
