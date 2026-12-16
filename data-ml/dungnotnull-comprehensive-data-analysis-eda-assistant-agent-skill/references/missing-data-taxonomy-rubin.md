# Missing-Data Taxonomy (Rubin) + Little's MCAR Test

**Sources:** D. B. Rubin (1976), *Inference and Missing Data*, Biometrika 63(3);
R. J. A. Little (1988), *A Test of Missing Completely at Random*, JASA 83(404).

## The taxonomy
- **MCAR** - Missing Completely At Random: missingness independent of observed
  and unobserved data. Complete-case analysis is unbiased (but loses power).
- **MAR** - Missing At Random: missingness depends only on *observed* data.
  Complete-case analysis can be biased; MAR-aware methods (multiple
  imputation) are appropriate.
- **MNAR** - Missing Not At Random: missingness depends on unobserved values.
  Cannot be confirmed from observed data alone; requires domain knowledge or
  sensitivity analysis.

## How the skill operationalizes it (`tools/missing_data.py`)
1. `little_mcar_test` - the standard Little's test over numeric columns:
   chi-square statistic, dof = sum(|O_g|) - p, p-value. Small p => reject MCAR.
2. `classify_missingness_mechanism` - per column, test the missingness
   indicator against observed values of every other column (point-biserial for
   numeric, chi-square for categorical) with a Bonferroni correction.
   - Any significant association => MAR (consistent with MAR).
   - No association => MCAR (not contradicted).
3. **MNAR is never confirmed from data.** Always appended as a non-excludable
   caveat requiring domain knowledge.

## Decision guidance emitted
- Little rejects MCAR => prefer multiple imputation over complete-case.
- Little does not reject MCAR + low missingness => complete-case may be OK.
- High-missingness column (>= 40%) => impute or drop; flag critical.
- Always recommend an MNAR sensitivity analysis when missingness is substantive.
