#!/usr/bin/env bash
# PostToolUse(Write|Edit) — format the touched Dart file, then analyze it and
# feed real analyzer errors straight back to the agent.
#
# This is the single highest-value hook in FlutterYard. It converts "the model
# thinks this compiles" into "the analyzer says this compiles", on every edit,
# with no prompting.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat)
FILE=$(hook_file_path "$PAYLOAD") || exit 0

[ -f "$FILE" ] || exit 0
case "$FILE" in *.dart) ;; *) exit 0 ;; esac
case "$FILE" in *build/*|*/.dart_tool/*) exit 0 ;; esac

ROOT=$(find_package_root "$FILE") || exit 0
DART=$(dart_cmd "$FILE")
[ -n "$DART" ] || exit 0

REL="${FILE#"$ROOT"/}"
now_ms() { python3 -c 'import time;print(int(time.time()*1000))' 2>/dev/null || echo 0; }
T0=$(now_ms)

# 1. Format. Silent on success; a formatting failure means a syntax error,
#    which analyze will report properly in step 2.
(cd "$ROOT" && $DART format --output=write "$FILE" >/dev/null 2>&1)

# 2. Analyze just this file — fast, and scoped to what actually changed.
OUT=$(cd "$ROOT" && $DART analyze --no-fatal-warnings "$FILE" 2>&1)
STATUS=$?
MS=$(( $(now_ms) - T0 )); [ "$MS" -lt 0 ] && MS=0

fy_event file.write "path=$REL" "lines=$(wc -l < "$FILE" 2>/dev/null | tr -d ' ')"

if [ $STATUS -eq 0 ]; then
  WARN=$(printf '%s' "$OUT" | grep -cE '^ +(warning|info) ' | tr -d ' ')
  fy_event check "name=analyze" "target=$REL" "status=pass" "ms=$MS" \
    "errors=0" "warnings=${WARN:-0}" "gate=0"

  # Surface warnings/infos without blocking, so they get triaged rather than accumulate.
  if printf '%s' "$OUT" | grep -qE '^ +(warning|info) '; then
    COUNT=$(printf '%s' "$OUT" | grep -cE '^ +(warning|info) ')
    advise "FlutterYard: $(basename "$FILE") analyzes clean (0 errors) with $COUNT warning/info:
$(printf '%s' "$OUT" | grep -E '^ +(warning|info) ' | head -10)

Not blocking. Triage these before you call the change done."
  fi
  exit 0
fi

ERRS=$(printf '%s' "$OUT" | grep -cE '^ +error ' | tr -d ' ')
FIRST=$(printf '%s' "$OUT" | grep -E '^ +error ' | head -1 | sed 's/^ *error - //')
if [ "$(fy_harness)" = "cursor" ]; then BLOCKING=false; else BLOCKING=true; fi
fy_event check "name=analyze" "target=$REL" "status=fail" "ms=$MS" \
  "errors=${ERRS:-1}" "gate=0" "blocking=$BLOCKING" "detail=$FIRST"

fy_enforce "FlutterYard: \`dart analyze $(basename "$FILE")\` failed. Fix these before continuing.

$OUT

Do not proceed to tests or to the next file until this analyzes clean."
