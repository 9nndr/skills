# Outlier Detection Methods

**Sources:** Tukey (1977); Iglewicz & Hoaglin (1993) modified Z-score;
Rousseeuw & Leroy (1987); Liu, Ting & Zhou (2008) Isolation Forest.

## Methods implemented (`tools/outlier_detection.py`)
1. **IQR (Tukey).** Flag values outside `[Q1 - k*IQR, Q3 + k*IQR]`, k=1.5
   (configurable via `EDA_IQR_MULTIPLIER`). Needs >=4 valid values.
2. **Modified Z-score (MAD).** `0.6745*(x - median)/MAD`, threshold 3.5. Robust
   to the masking effect that breaks the classic Z-score. Falls back to mean
   absolute deviation if MAD == 0.
3. **Classic Z-score (mean/std).** Threshold 3.0. Less robust; included for
   comparison. Needs >=3 valid values and non-zero variance.
4. **Isolation Forest.** Joint anomaly detection across numeric columns
   (contamination configurable via `EDA_IF_CONTAMINATION`). Requires >=2
   numeric columns, >=8 rows, and the `enable_isolation_forest` flag.

## Reconciliation
- `union_count` - flagged by any method.
- `consensus_count` - flagged by both IQR and MAD (the two robust methods).
- `agreement` - consensus / union. Low agreement => investigate whether
  outliers are errors vs valid extreme values.

## Guardrails
- A constant or near-constant column has no detectable outliers (report note).
- Automated flags are hypotheses, not ground truth; cross-check with domain
  context and the univariate visualization.
