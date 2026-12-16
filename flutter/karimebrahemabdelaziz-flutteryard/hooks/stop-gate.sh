#!/usr/bin/env bash
# Stop (Claude Code) / stop (Cursor) — the last line of defence.
#
# Why this exists: Claude Code's PostToolUse can block a bad write outright.
# Cursor's postToolUse cannot — its output schema has no `permission` field —
# so under Cursor a failing analyzer is only a strongly-worded note.
#
# This hook closes that gap at task granularity rather than edit granularity:
# when the agent tries to FINISH, the whole changed set is analyzed, and if it
# is red the agent is sent back to work. Under Cursor via `followup_message`,
# under Claude Code by refusing the stop.
#
# It is a genuine improvement for both harnesses — "the agent cannot end the
# task with a broken tree" is a stronger guarantee than "the agent cannot make
# one bad edit".
#
# Loop safety: Cursor caps re-entry with `loop_limit` in hooks.json, and this
# hook additionally refuses to fire twice in a row for the same failure.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat 2>/dev/null || printf '{}')

# Claude Code sets stop_hook_active when it is already re-entering from a Stop
# hook. Never chain off our own follow-up.
[ "$(json_field "$PAYLOAD" stop_hook_active)" = "True" ] && exit 0
[ "$(json_field "$PAYLOAD" stop_hook_active)" = "true" ] && exit 0

is_dart_project "$PWD" || exit 0
ROOT=$(find_package_root "$PWD") || exit 0
DART=$(dart_cmd "$PWD")
[ -n "$DART" ] || exit 0

# Only consider files this task actually touched. A repo that was already red
# before the agent started is not the agent's problem, and blocking on it would
# make the gate un-passable.
if command -v git >/dev/null 2>&1 && git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
  CHANGED=$(git -C "$ROOT" status --porcelain 2>/dev/null \
            | awk '{print $NF}' | grep '\.dart$' \
            | grep -vE '\.(g|freezed|mocks|gr|config)\.dart$' || true)
else
  CHANGED=""
fi
[ -n "$CHANGED" ] || exit 0

# Re-entry guard: if we already reported this exact set and nothing changed,
# let the agent stop rather than looping forever.
STAMP_DIR="${TMPDIR:-/tmp}/flutteryard"
mkdir -p "$STAMP_DIR" 2>/dev/null || true
STAMP="$STAMP_DIR/stopgate-$(printf '%s' "$ROOT" | cksum | awk '{print $1}')"

EXISTING=""
for f in $CHANGED; do [ -f "$ROOT/$f" ] && EXISTING="$EXISTING $ROOT/$f"; done
[ -n "$EXISTING" ] || exit 0

# shellcheck disable=SC2086
OUT=$(cd "$ROOT" && $DART analyze --no-fatal-warnings $EXISTING 2>&1)
STATUS=$?

if [ $STATUS -eq 0 ]; then
  rm -f "$STAMP" 2>/dev/null || true
  fy_event gate "gate=0" "name=Static" "status=pass" \
    "detail=analyze clean on $(printf '%s' "$CHANGED" | wc -l | tr -d ' ') changed file(s)"
  fy_event session.end "status=completed"
  exit 0
fi

SIG=$(printf '%s' "$OUT" | cksum | awk '{print $1}')
if [ -f "$STAMP" ] && [ "$(cat "$STAMP" 2>/dev/null)" = "$SIG" ]; then
  # Same failure twice: say so once more, but don't trap the session.
  rm -f "$STAMP" 2>/dev/null || true
  fy_note "FlutterYard stop gate: the analyzer is still red on the files this task
touched, and the previous prompt did not resolve it. Stopping anyway so you are
not trapped — but Gate 0 has NOT passed, and the task should not be reported as
done.

$OUT"
fi
printf '%s' "$SIG" > "$STAMP" 2>/dev/null || true

COUNT=$(printf '%s' "$OUT" | grep -cE '^ +error ' || true)

fy_event gate "gate=0" "name=Static" "status=fail" "errors=${COUNT:-1}" \
  "detail=stop gate refused the finish — analyzer red on changed files"

fy_followup "FlutterYard stop gate: Gate 0 has not passed. \`dart analyze\` reports
$COUNT error(s) in files this task changed. Do not finish here.

$OUT

Fix these, then re-run \`dart analyze\` on the changed files. If a finding is
genuinely not yours to fix, say so explicitly and report Gate 0 as FAILED with
the reason — do not report the task as done with a red tree."
