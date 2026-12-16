# Statistical Test Selection by Variable Kind

**Sources:** Salkind (2010) Encyclopedia of Research Design; Fisher (1925);
Pearson (1895); Spearman (1904); Cramer (1946); Bergsma (2013).

## Decision table (implemented in `tools/relationship_tests.select_relationship_test`)
| Variable A kind | Variable B kind | Test | Effect size |
|---|---|---|---|
| numeric continuous/discrete | numeric continuous/discrete | Pearson r | r (+ 95% Fisher-z CI) |
| numeric x numeric (monotonic) | - | Spearman rho | rho |
| boolean | numeric | point-biserial r | r |
| categorical (>=2 levels) | numeric | one-way ANOVA | eta-squared |
| categorical | categorical | Cramer's V (Bergsma-corrected) | V |
| datetime | anything | line / time-series | - |

## Minimums
- Pearson/Spearman need >=3 paired non-null values and non-zero variance.
- ANOVA needs >=2 groups and >=3 samples; report eta-squared
  (between-group SS / total SS).
- Cramer's V uses the Bergsma (2013) bias correction; report dof and chi-square.

## Significance & multiple comparisons
- Default alpha 0.05 (`EDA_ALPHA`). For the missingness mechanism tests, a
  Bonferroni correction is applied over the number of tests.
- Effect size is reported alongside p-value; never report significance alone.

## Guardrail
Correlation is not causation; a single outlier can drive Pearson (cross-check
with Spearman and the outlier sub-agent before over-interpreting).
