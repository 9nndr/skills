# Changelog

All notable changes to the Comprehensive Data Analysis & EDA Assistant.

## [1.1.0] - 2026-08-03
### Added
- `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md`: 24 applied scientific papers with
  explicit project mappings (traceability from every number to named science).
- Research-grounded accuracy upgrades in `tools/`:
  - **VIF** (Marquardt 1970; O'Brien 2007) quantitative multicollinearity
    (`relationship_tests.variance_inflation_factors`) + `vif_multicollinearity`
    data-quality flags.
  - **Holm-Bonferroni** (1979) multiple-comparison correction over pairwise
    relationship p-values (`holm_significant_relationships`).
  - **Levene/Brown-Forsythe** (1960/1974) equal-variance checks alongside ANOVA
    (`levene_results`).
  - **Freedman-Diaconis** (1981) histogram bin rule
    (`visualization_selector.freedman_diaconis_bins`).
  - **Shapiro-Wilk** (1965) normality flag already present; now cited.
- `tools/report_writer.py`: deterministic Markdown/HTML narrative report from
  the validated artifact (`scripts/run_eda.py --report`).
- `assets/sample-eda-report.md`: example narrative report.
- Open-source polish: `CONTRIBUTING.md`, `Makefile`, `py.typed` markers.
- 22 new tests (`test_report_writer.py`, `test_upgrades.py`).

### Changed
- `FRAMEWORKS_CITED` extended to 15 actively-computed methods.
- `docs/shared-eda-artifact-schema.md` documents `vif`/`levene_results`/
  `holm_significant_relationships`.

## [1.0.0] - 2026-08-03
### Added
- Initial production-grade skill: skill-registry pattern, CoT router, 7
  sub-agents, deterministic engine, hooks/event bus, schema validator,
  knowledge updater, 5 sample datasets, 12 test scenarios, CI.
