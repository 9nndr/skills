# CRISP-DM Data-Understanding Phase Checklist

**Source:** C. Shearer (2000), *The CRISP-DM Model*, Journal of Data Warehousing.

## Data-understanding goals (the skill's scope)
The EDA skill operationalizes the **Data Understanding** phase (not modeling).
Confirm each item for the dataset under analysis:

1. **Initial data collection** - what is the source, format, and how was it
   loaded? (Captured in `dataset.source` + ingest preview.)
2. **Data description** - row/column counts, dtypes, and *semantic* kinds
   (continuous/discrete/nominal/ordinal/boolean/datetime/identifier/text).
3. **Data exploration** - distributions, central tendency, dispersion, shape;
   pairwise relationships; subgroup breakdowns.
4. **Data quality verification** - duplicates, missingness, outliers, constant
   columns, high cardinality, leakage risk, class imbalance.

## Checklist enforced by the skill
- [ ] Dataset shape and column kinds reported.
- [ ] Descriptive statistics per column.
- [ ] Missing-data diagnostics (mechanism + Little's test).
- [ ] Outlier detection (multi-method).
- [ ] Relationship discovery (correct test per pair kind).
- [ ] Data-quality flags prioritized by severity.
- [ ] Limitations and assumptions surfaced (do not proceed to modeling
      claims inside the EDA phase).

## Boundary
Anything beyond understanding (feature engineering, model selection,
evaluation) is a *next step*, reported as a modeling suggestion, not performed
inside this skill.
