# Contributing

Thank you for considering a contribution to the Comprehensive Data Analysis &
EDA Assistant. This is a production-grade, open-source skill; please keep
changes deterministic, tested, and framework-grounded.

## Development setup

```bash
pip install -r requirements.txt -r requirements-dev.txt
make setup        # verify env + registry + knowledge base
```

## Before opening a PR

1. **Tests:** `make test` - all tests must pass.
2. **Lint:** `make lint` - ruff must be clean.
3. **Types:** `make typecheck` - mypy must be clean.
4. **Validate:** `make validate` - the sample artifact and registry must
   validate.
5. **No placeholders:** no stubs, TODOs, or dummy returns. All code must be
   real and functional.
6. **Framework-grounded:** any new statistical method must cite a named source
   in `RESEARCH-PAPER-KNOWLEDGE-BRAIN.md` (with an "Applied in this project"
   mapping) and add a reference extract in `references/` when substantive.
7. **Determinism:** numeric work belongs in `tools/` (pandas/scipy/sklearn),
   never recomputed by the LLM. The LLM only synthesizes narrative.
8. **Quality gates:** respect the non-skippable gates in `SKILL.md`; update
   `assets/eda-report-schema.json` + `tools/schema_validator.py` when the
   artifact shape changes, and update tests.

## Adding a new sub-agent / capability

1. Add a `SkillRecord` to `assets/skill-registry.json` (with inputs/outputs
   schemas, `depends_on`, and quality gates).
2. Add the markdown prompt in `skills/`.
3. Add the deterministic handler in `tools/` and wire it via `tools/pipeline.py`.
4. Add tests in `tests/` and a scenario in `tests/test-scenarios.md`.
5. Update `SKILL.md`, `PROJECT-DEVELOPMENT-PHASE-TRACKING.md`, and
   `CHANGELOG.md`.

## License

By contributing you agree your contributions are licensed under the project MIT
license.
