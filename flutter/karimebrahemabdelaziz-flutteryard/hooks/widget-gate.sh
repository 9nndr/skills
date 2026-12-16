#!/usr/bin/env bash
# Stop (Claude Code) / stop (Cursor) — Gate 1 at task granularity.
#
# `stop-gate.sh` owns Gate 0: the changed files compile. This owns Gate 1: every
# widget the task touched is catalogued, has a golden, and is rendered in every
# locale the project ships.
#
# It runs at Stop rather than on write because none of those artifacts can exist
# before the widget does. Blocking a widget's first write on a missing golden
# would deadlock the agent; refusing the FINISH does not.
#
# Everything it needs is already recorded: `.flutteryard/profile.md` says which
# locales the app ships, and the Widgetbook catalogue says which are rendered.
# A gate that cannot be evaluated reports SKIPPED with a reason — never a
# silent pass.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat 2>/dev/null || printf '{}')

# Never chain off our own follow-up.
[ "$(json_field "$PAYLOAD" stop_hook_active)" = "True" ] && exit 0
[ "$(json_field "$PAYLOAD" stop_hook_active)" = "true" ] && exit 0

is_dart_project "$PWD" || exit 0
ROOT=$(find_package_root "$PWD") || exit 0
DART=$(dart_cmd "$PWD")
[ -n "$DART" ] || exit 0

SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/shared/scripts/check_widgets.dart"
[ -f "$SCRIPT" ] || exit 0

# Only files this task touched. A brownfield repo full of pre-existing
# violations must stay usable, or the gate gets disabled within a week.
if command -v git >/dev/null 2>&1 && git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
  CHANGED=$(git -C "$ROOT" status --porcelain 2>/dev/null \
            | awk '{print $NF}' | grep '\.dart$' \
            | grep -vE '\.(g|freezed|mocks|gr|config)\.dart$' \
            | grep -vE '\.stories\.dart$' \
            | grep -vE '(^|/)test/' || true)
else
  CHANGED=""
fi
[ -n "$CHANGED" ] || exit 0

EXISTING=""
for f in $CHANGED; do [ -f "$ROOT/$f" ] && EXISTING="$EXISTING $ROOT/$f"; done
[ -n "$EXISTING" ] || exit 0

STAMP_DIR="${TMPDIR:-/tmp}/flutteryard"
mkdir -p "$STAMP_DIR" 2>/dev/null || true
STAMP="$STAMP_DIR/widgetgate-$(printf '%s' "$ROOT" | cksum | awk '{print $1}')"

# shellcheck disable=SC2086
OUT=$(cd "$ROOT" && $DART run "$SCRIPT" $EXISTING \
        --rules missing-story,missing-golden,locale-coverage 2>&1)
STATUS=$?

# Only a clean exit 1 means "violations found". Anything else is the verifier
# itself failing, and must never block a session.
if [ $STATUS -eq 0 ]; then
  rm -f "$STAMP" 2>/dev/null || true
  SKIPPED=$(printf '%s' "$OUT" | grep -c 'SKIPPED' | tr -d ' ')
  if [ "${SKIPPED:-0}" -gt 0 ]; then
    fy_event gate "gate=1" "name=Widgetbook" "status=skipped" \
      "detail=$(printf '%s' "$OUT" | grep 'SKIPPED' | head -1 | sed 's/^ *SKIPPED  *//')"
  else
    fy_event gate "gate=1" "name=Widgetbook" "status=pass" \
      "detail=story, golden and locale coverage on $(printf '%s' "$CHANGED" | wc -l | tr -d ' ') changed file(s)"
  fi
  exit 0
fi
[ $STATUS -eq 1 ] || exit 0

SIG=$(printf '%s' "$OUT" | cksum | awk '{print $1}')
if [ -f "$STAMP" ] && [ "$(cat "$STAMP" 2>/dev/null)" = "$SIG" ]; then
  # Same gap twice: say it once more, but don't trap the session.
  rm -f "$STAMP" 2>/dev/null || true
  fy_note "FlutterYard widget gate: the same Gate 1 gaps are still open, and the
previous prompt did not close them. Stopping anyway so you are not trapped — but
Gate 1 has NOT passed, and the task should not be reported as done.

$OUT"
fi
printf '%s' "$SIG" > "$STAMP" 2>/dev/null || true

COUNT=$(printf '%s' "$OUT" | grep -cE '^\s+\[' | tr -d ' ')

fy_event gate "gate=1" "name=Widgetbook" "status=fail" "errors=${COUNT:-1}" \
  "detail=widget gate refused the finish — story, golden or locale coverage missing"

fy_followup "FlutterYard widget gate: Gate 1 has not passed. ${COUNT:-1} gap(s) in the
widgets this task changed. Do not finish here.

$OUT

Every widget needs a Widgetbook entry and a golden, rendered in every locale the
project ships (\`i18n.locales\` in .flutteryard/profile.md). Use
\`flutteryard:widgetbook\` for the catalogue entry and \`flutteryard:golden-tests\`
for the goldens.

If a gate genuinely cannot run here, report Gate 1 as SKIPPED with the reason —
do not report the task as done with widgets that were never rendered."
