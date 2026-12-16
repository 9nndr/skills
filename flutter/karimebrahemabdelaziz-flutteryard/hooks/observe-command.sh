#!/usr/bin/env bash
# PostToolUse(Bash) / afterShellExecution — turn the commands the agent actually
# runs into structured steps for the viewer.
#
# This is the difference between a viewer that shows file writes and one that
# shows *work*. `flutter test` is Gate 1 and Gate 4. `maestro run` is Gate 3.
# `flutter build` is a release. None of that requires the skills to cooperate —
# it reports what genuinely executed, which is the only thing worth reporting.
#
# Purely observational: never blocks, never rewrites, exits 0 always.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat 2>/dev/null || printf '{}')

# Cursor's afterShellExecution puts it at the top level; Claude Code nests it.
CMD=$(json_field "$PAYLOAD" command)
[ -n "$CMD" ] || CMD=$(json_field "$PAYLOAD" tool_input.command)
[ -n "$CMD" ] || exit 0

# Cursor puts the text in `output`; Claude Code's Bash tool_response is an
# object with the streams inside it. json_field yields nothing for objects, so
# these fall through in order rather than matching the container.
OUT=$(json_field "$PAYLOAD" output)
[ -n "$OUT" ] || OUT=$(json_field "$PAYLOAD" tool_response.stdout)
[ -n "$OUT" ] || OUT=$(json_field "$PAYLOAD" tool_output)
[ -n "$OUT" ] || OUT=$(json_field "$PAYLOAD" tool_response)
[ -n "$OUT" ] || OUT=$(json_field "$PAYLOAD" tool_response.stderr)

DUR=$(json_field "$PAYLOAD" duration)

# Classify. Order matters — the most specific pattern wins.
CLS=""; GATE=""; LABEL=""
case "$CMD" in
  *"maestro "*)                          CLS="device";  GATE=3;  LABEL="Maestro on device" ;;
  *"flutter test"*)                      CLS="test";    GATE=1;  LABEL="flutter test" ;;
  *"flutter drive"*)                     CLS="test";    GATE=3;  LABEL="integration test" ;;
  *"flutter build"*)                     CLS="build";   GATE="";  LABEL="release build" ;;
  *"flutter run"*)                       CLS="run";     GATE="";  LABEL="app run" ;;
  *"build_runner"*)                      CLS="codegen"; GATE="";  LABEL="build_runner" ;;
  *"dart analyze"*|*"flutter analyze"*)  CLS="analyze"; GATE=0;  LABEL="dart analyze" ;;
  *"dart format"*)                       exit 0 ;;   # noise; the write hook covers it
  *"check_layers.dart"*)                 CLS="layers";  GATE="";  LABEL="layer check" ;;
  *"ffmpeg"*|*"ffprobe"*)                CLS="motion";  GATE=3;  LABEL="frame analysis" ;;
  *"widgetbook_cli"*|*"cloud build push"*) CLS="catalogue"; GATE=1;  LABEL="Widgetbook Cloud push" ;;
  *) exit 0 ;;                                       # everything else is not a step
esac

# Outcome. Prefer an explicit exit code if the harness gave us one, else read
# the output the way a human would.
STATUS=unknown
CODE=$(json_field "$PAYLOAD" exit_code)
[ -n "$CODE" ] || CODE=$(json_field "$PAYLOAD" tool_response.exit_code)
if [ -n "$CODE" ]; then
  [ "$CODE" = "0" ] && STATUS=pass || STATUS=fail
elif [ -n "$OUT" ]; then
  case "$OUT" in
    *"No issues found"*|*"All tests passed"*) STATUS=pass ;;
    *"Flow Passed"*|*"✅"*)                   STATUS=pass ;;
    *"Some tests failed"*|*"Test failed"*)    STATUS=fail ;;
    *"issues found"*|*"error •"*|*" error - "*) STATUS=fail ;;
    *"Flow Failed"*|*"FAILED"*)               STATUS=fail ;;
    *) STATUS=pass ;;
  esac
fi

# A few cheap, high-value details pulled out of the output.
DETAIL=""
case "$CLS" in
  test)
    P=$(printf '%s' "$OUT" | grep -oE '\+[0-9]+' | tail -1 | tr -d '+')
    F=$(printf '%s' "$OUT" | grep -oE '\-[0-9]+' | tail -1 | tr -d '-')
    [ -n "$P" ] && DETAIL="${P} passed"
    [ -n "$F" ] && [ "$F" != "0" ] && DETAIL="${DETAIL}, ${F} failed" && STATUS=fail
    ;;
  analyze)
    N=$(printf '%s' "$OUT" | grep -oE '[0-9]+ issues? found' | head -1)
    [ -n "$N" ] && DETAIL="$N"
    printf '%s' "$OUT" | grep -q "No issues found" && DETAIL="no issues"
    ;;
  device)
    printf '%s' "$OUT" | grep -qiE 'flow (passed|completed)' && DETAIL="flow green"
    ;;
esac

# Trim the command so the viewer shows a step, not a paste.
SHORT=$(printf '%s' "$CMD" | tr '\n' ' ' | cut -c1-120)

ARGS=(command.run "class=$CLS" "label=$LABEL" "status=$STATUS" "cmd=$SHORT")
[ -n "$GATE" ]   && ARGS+=("gate=$GATE")
[ -n "$DETAIL" ] && ARGS+=("detail=$DETAIL")
[ -n "$DUR" ]    && ARGS+=("ms=$DUR")
fy_event "${ARGS[@]}"

# A command that maps to a gate is the most trustworthy gate signal there is:
# it actually ran.
if [ -n "$GATE" ] && [ "$STATUS" != "unknown" ]; then
  GN=""
  case "$GATE" in
    0) GN=Static ;; 1) GN=Widgetbook ;; 2) GN="Figma parity" ;;
    3) GN=Device ;;  4) GN=Behaviour ;;  5) GN=Performance ;;
  esac
  fy_event gate "gate=$GATE" "name=$GN" "status=$STATUS" "source=observed" \
    "detail=${DETAIL:-$LABEL}"
fi

exit 0
