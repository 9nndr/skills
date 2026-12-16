#!/usr/bin/env bash
# SessionStart (Claude Code) / sessionStart (Cursor) —
# orient the agent in this specific Flutter project.
#
# Prints the profile summary into context and flags drift between what the
# profile recorded and what the machine actually has installed. Never blocks.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat 2>/dev/null || printf '{}')

is_dart_project "$PWD" || exit 0

# Open a fresh run for the viewer. session_id (Claude Code) / conversation_id
# (Cursor) keeps the id stable across a restart of the same conversation.
SID=$(json_field "$PAYLOAD" session_id)
[ -n "$SID" ] || SID=$(json_field "$PAYLOAD" conversation_id)
fy_event_session "$SID"

PROFILE=$(profile_path "$PWD")
OUT=""
add() { OUT="${OUT}$1
"; }

if [ ! -f "$PROFILE" ]; then
  fy_context "[FlutterYard] This is a Dart/Flutter project with no .flutteryard/profile.md.

Skills need the profile to know the project's state management, routing, codegen,
Widgetbook version, and design-token location — without it they will guess.

Run the \`onboard\` skill before doing Flutter work here."
fi

add "[FlutterYard] Project profile — every skill must honour this:"
add ""
add "$(sed -n '/^```yaml/,/^```/p' "$PROFILE" | sed '1d;$d')"
add ""

# --- Drift checks ---------------------------------------------------------
FLUTTER=$(flutter_cmd "$PWD")
if [ -n "$FLUTTER" ]; then
  ACTUAL=$($FLUTTER --version 2>/dev/null | sed -n '1s/.*Flutter \([0-9][^ ]*\).*/\1/p')
  RECORDED=$(grep -E '^flutter:' "$PROFILE" | head -1 | sed 's/^flutter: *//' | tr -d '"'"'"' ')
  if [ -n "$ACTUAL" ] && [ -n "$RECORDED" ] && [ "$ACTUAL" != "$RECORDED" ]; then
    add "[FlutterYard] ⚠ Flutter drift: profile says $RECORDED, installed is $ACTUAL."
    add "  Goldens and generated code may be stale. Re-run the \`onboard\` skill to refresh,"
    add "  and expect golden diffs that are environmental rather than real."
    add ""
  fi
fi

# Design tokens that haven't been synced in a while are a silent correctness risk:
# the agent will build against values the designer has already changed.
SYNCED=$(grep -E '^ *synced:' "$PROFILE" | head -1 | sed 's/.*synced: *//' | tr -d '"'"'"' ')
if [ -n "$SYNCED" ] && command -v python3 >/dev/null 2>&1; then
  AGE=$(python3 - "$SYNCED" <<'PY' 2>/dev/null
import sys, datetime
try:
    d = datetime.date.fromisoformat(sys.argv[1].strip())
    print((datetime.date.today() - d).days)
except Exception:
    pass
PY
)
  if [ -n "$AGE" ] && [ "$AGE" -gt 14 ]; then
    add "[FlutterYard] ⚠ Design tokens last synced $AGE days ago."
    add "  Run the \`design-system\` skill before building anything from a design."
    add ""
  fi
fi

fy_context "$OUT"
