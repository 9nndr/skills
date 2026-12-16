## What this changes

<!-- One or two sentences. -->

## Which check proves it works

<!--
FlutterYard's rule: a claim is not a result. Name the thing that verifies this change —
a CI job, a fixture under shared/scripts/fixtures/, or a real project you ran it against.
"I tested it manually" is fine if you say what you observed.
-->

## Checklist

- [ ] `shellcheck hooks/*.sh tools/*.sh viewer/*.sh` passes
- [ ] `dart format` and `dart analyze` clean on the three Dart sources (not the fixtures)
- [ ] JSON manifests still parse
- [ ] If a hook changed: wired in **both** `hooks/hooks.json` and `cursor/hooks.template.json`
- [ ] If a skill was added or renamed: listed in `README.md` and `site/docs.html`
- [ ] If behaviour differs between harnesses: `docs/cursor.md` parity table updated
- [ ] `CHANGELOG.md` → `## [Unreleased]` updated
- [ ] Version numbers **not** bumped by hand — `tools/release.sh` owns those

## Related issues

<!-- Closes #123 -->
