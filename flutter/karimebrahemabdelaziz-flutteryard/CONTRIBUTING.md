# Contributing to FlutterYard

FlutterYard is a kit of skills, agents and hooks. Its whole premise is that opinions must be
enforceable, so the bar for a contribution is the same bar the kit sets for the agent:

> **A claim is not a result.** If your change can't be attached to a lint rule, a test, or a
> measured number, it belongs in `references/` — or nowhere.

## Getting set up

No build step and no package manager. You need `bash`, `git`, the Dart SDK (for
`shared/scripts/` and `viewer/`), and `shellcheck` for the lint job.

```bash
git clone https://github.com/KarimEbrahemAbdelaziz/FlutterYard
cd FlutterYard
```

To try your change against a real project, install it into one:

```bash
tools/install-cursor.sh --link /path/to/your/flutter/app   # symlink; edits are live
tools/install-cursor.sh --check /path/to/your/flutter/app  # report drift, change nothing
```

## Run the checks CI runs

Every one of these runs in `.github/workflows/ci.yml`. Run them before opening a PR.

```bash
shellcheck hooks/*.sh tools/*.sh viewer/*.sh          # shell lint
bash -n hooks/*.sh tools/*.sh viewer/*.sh             # syntax only

# JSON manifests must parse
for f in .claude-plugin/plugin.json .claude-plugin/marketplace.json \
         hooks/hooks.json cursor/hooks.template.json; do
  python3 -m json.tool "$f" >/dev/null && echo "ok  $f"
done

# Dart format + lint. Note the explicit file list: shared/scripts/fixtures/
# is NOT included. Those files import package:flutter and are deliberately
# malformed — they are input for the checker, not compilable Dart.
DART_SRC="shared/scripts/check_widgets.dart \
          skills/architecture/scripts/check_layers.dart \
          viewer/serve.dart"
dart format --output=none --set-exit-if-changed $DART_SRC
dart analyze --fatal-infos $DART_SRC

# The widget checker's own self-test: good/ must pass, every bad/ must fail
dart run shared/scripts/check_widgets.dart shared/scripts/fixtures/good \
  --rules single-widget,widget-function,orphan-private

for f in shared/scripts/fixtures/bad/*.dart; do
  dart run shared/scripts/check_widgets.dart "$f" --quiet \
    --rules single-widget,widget-function,orphan-private >/dev/null 2>&1 \
    && echo "REGRESSION: $f should have been rejected"
done
```

## Adding a skill

`docs/authoring.md` is the standard, not a suggestion. A skill is not mergeable until it has:

1. A **verifier** — the command that decides whether the skill's work is done. A skill whose
   only output is prose is a doc, not a skill.
2. A **SKILL.md** in the shared Agent Skills format, so it works byte-identically on Claude Code
   and Cursor. Nothing harness-specific goes in a skill file.
3. **Version-sensitive detail in `references/`**, so it can rot in isolation.
4. An entry in `README.md`'s contents table and in `site/docs.html`.

## Adding or changing a hook

Hooks are the deterministic layer. Rules:

- One script per behaviour, in `hooks/`, `chmod +x`, `#!/usr/bin/env bash` + `set -euo pipefail`.
- Source `hooks/_lib.sh` — it holds the ~70-line adapter that makes the same script work on both
  harnesses. Harness-specific output belongs there and nowhere else.
- Wire it in **both** `hooks/hooks.json` (Claude Code) and `cursor/hooks.template.json` (Cursor).
  CI does not currently catch a hook wired in only one; reviewers do.
- A hook must **no-op silently** outside a Dart project, and must never block on something it
  cannot explain. `FY_TELEMETRY=0` must keep working.
- Update the parity table in `docs/cursor.md` if the two harnesses behave differently.

## Style

- Prose in skills: short, declarative, second person. Cut anything an agent would skim.
- Shell: POSIX-ish bash, no dependencies beyond coreutils and the Dart SDK.
- Dart in `shared/` and `viewer/`: `dart:io` only. Zero package dependencies is a feature.

## Pull requests

Small and single-purpose. Say in the description **which check proves it works** — the CI job,
the fixture, or the project you ran it against. A PR that changes behaviour without a way to
observe the change will be asked for one.

By contributing you agree your work is licensed under the [MIT License](LICENSE).
