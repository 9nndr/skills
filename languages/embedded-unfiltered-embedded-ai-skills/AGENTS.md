# Library development

This workspace maintains private, reusable embedded engineering skills. The global instructions intended for other projects live in `config/AGENTS.md`.

- Preserve standalone installation of every skill. Put domain decisions in its entry point and link substantial procedures or deterministic tools only when needed.
- Maintain `manifest.json`, the catalog, and activation cases when a skill or profile changes. Keep examples synthetic and credit upstream documentation. Keep proprietary SDK material, credentials and local captures outside this repository.
- Validate changes with `python3 scripts/validate-skills.py`, `python3 -m unittest discover -s tests -v` and Bash syntax checks. Run installer tests with disposable HOME and CODEX_HOME. Distinguish skill definition validation, model evaluations and target verification.
- Treat install manifests as ownership records. Keep destructive operations explicit, refuse local drift, and preserve unrelated files. Do not change the real global Codex environment, commit, push or publish without authorization.
