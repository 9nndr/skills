# Contributing to play-store-publishing-skills

Thank you for helping! New checks, SDK mappings, fixes, fixtures and clearer docs are all
welcome. Comment on an issue before you start so nobody else picks the same one.

## Good first issues

1. data_safety_map.py: more SDK mappings (Unity Ads, AppLovin, Pangle, Clarity, Hotjar)
2. data_safety_map.py: read `libs.versions.toml` aliases and React Native `package.json`
3. permission_audit.py: read the manifest straight from an `.aab` or `.apk` (zip + binary XML)
4. listing_lint.py: per-language promotional word lists (Hindi, Urdu, Arabic)
5. closed_test_tracker.py: read the tester list exported from a Google Group
6. New skill: in-app products and subscriptions checklist (see roadmap)

## Development setup

```bash
git clone https://github.com/saizul/play-store-publishing-skills.git
cd play-store-publishing-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- Findings say what is wrong, where, and how to fix it.
- Policy statements link to or name the Play Help Center page and say they can change.
- No real tester emails, package names of real apps or personal data in fixtures.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.
