# Cross-Skill Reuse Map - `data-science` cluster

How `comprehensive-data-analysis` reuses and is reused by sibling cluster skills.

## Reused by this skill
| Sibling / sub-skill | Reuse point | Why |
|---|---|---|
| `feature-engineering` column-kind taxonomy | descriptive statistics | Refined kinds drive test + chart selection. |
| `data-quality-monitoring` flag catalog | data-quality flagging | Shared flag IDs/severities for dashboards. |
| `model-selection-readiness` gate | report synthesis | Consumer checks critical flags before modeling. |

## Reused by sibling skills
| This skill output | Sibling consumer | How they use it |
|---|---|---|
| `eda-report-artifact/v1` | `feature-engineering` | Reads column kinds + multicollinearity flags to select encodings. |
| `eda-report-artifact/v1` | `model-selection-readiness` | Reads critical `data_quality_flags` + `confidence` as a readiness gate. |
| `eda-report-artifact/v1` | `data-quality-monitoring` | Diff artifacts over time for drift/regression. |
| `sub-descriptive-statistics` engine | Any `data-science` skill | Reusable descriptive-statistics handler. |
| `sub-relationship-discovery` test selector | Any `data-science` skill | Reusable test-selection decision table. |

## Shared sub-skills available for reuse
- `skills/sub-descriptive-statistics.md` + `tools/statistical_engine.py`
- `skills/sub-missing-data-diagnostics.md` + `tools/missing_data.py`
- `skills/sub-outlier-detection.md` + `tools/outlier_detection.py`
- `skills/sub-relationship-discovery.md` + `tools/relationship_tests.py`
- `skills/sub-visualization-selector.md` + `tools/visualization_selector.py`
- `skills/sub-data-quality-flagging.md` + `tools/data_quality.py`

## Integration touchpoints
- **Input handoff**: sibling skills pass a DataFrame or a path; this skill
  loads it via `scripts.ingest_dataset`.
- **Output handoff**: this skill appends the `eda-report-artifact/v1` block to
  its deliverable, labeled for machine parsing.
- **Quality-gate handoff**: siblings can trust the artifact passed schema +
  semantic validation before consuming it.
