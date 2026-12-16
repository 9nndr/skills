#!/usr/bin/env bash
# PostToolUse(Write|Edit) — enforce the two structural rules that are properties
# of the file itself, the moment it is written.
#
#   one widget per file        a second widget is a file that wants splitting
#   no widget-returning helper `Widget _buildRow()` rebuilds with its parent
#                              every time and can never be const
#
# Only these two, and deliberately so. Whether a golden or a story exists is NOT
# checkable here — neither can exist before the widget does, and blocking on
# them would deadlock the agent on its first write. `widget-gate.sh` checks
# those when the task tries to finish.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat)
FILE=$(hook_file_path "$PAYLOAD") || exit 0

[ -f "$FILE" ] || exit 0
case "$FILE" in *.dart) ;; *) exit 0 ;; esac
case "$FILE" in
  *build/*|*/.dart_tool/*|*/test/*|*_test.dart) exit 0 ;;
  *.g.dart|*.freezed.dart|*.mocks.dart|*.gr.dart|*.config.dart) exit 0 ;;
  *.stories.dart) exit 0 ;;
esac

ROOT=$(find_package_root "$FILE") || exit 0
DART=$(dart_cmd "$FILE")
[ -n "$DART" ] || exit 0

# The script travels with the plugin, so resolve it relative to this hook —
# CLAUDE_PLUGIN_ROOT is not set under Cursor.
SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/shared/scripts/check_widgets.dart"
[ -f "$SCRIPT" ] || exit 0

REL="${FILE#"$ROOT"/}"

OUT=$(cd "$ROOT" && $DART run "$SCRIPT" "$FILE" \
        --rules single-widget,widget-function,orphan-private --quiet 2>&1)
STATUS=$?

# A crash in the verifier must never break the session. Only a clean exit 1 —
# "I found violations" — is allowed to stop anything.
if [ $STATUS -eq 0 ]; then
  fy_event check "name=widget-structure" "target=$REL" "status=pass" "gate=0"
  exit 0
fi
if [ $STATUS -ne 1 ]; then
  exit 0
fi

COUNT=$(printf '%s' "$OUT" | grep -cE '^\s+\[' | tr -d ' ')
FIRST=$(printf '%s' "$OUT" | grep -oE '\[[a-z-]+\]' | head -1 | tr -d '[]')
if [ "$(fy_harness)" = "cursor" ]; then BLOCKING=false; else BLOCKING=true; fi
fy_event check "name=widget-structure" "target=$REL" "status=fail" \
  "errors=${COUNT:-1}" "gate=0" "blocking=$BLOCKING" "detail=$FIRST"

fy_enforce "FlutterYard: $(basename "$FILE") breaks the widget structure rules.

$OUT

One widget per file, and no method or getter that returns a Widget — extract it
into a widget class instead. Both are rebuild-cost rules, not style preferences:
a widget-returning method can never be const and rebuilds with its parent."
