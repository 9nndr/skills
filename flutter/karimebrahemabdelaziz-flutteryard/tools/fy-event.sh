#!/usr/bin/env bash
# fy-event — report a step to the FlutterYard viewer from inside a skill.
#
# The hooks give the viewer an automatic spine: writes, analyzer results,
# blocks, and any command that actually ran. What they cannot see is intent —
# which skill is active, which agent is working, and the gates only a human or
# a judgement call can settle (Figma parity, a motion verdict).
#
# This is how a skill reports those. Optional: the viewer works without it, it
# just shows fewer of the gates as reported.
#
#   fy-event skill   figma-to-widget
#   fy-event agent   flutter-ui-engineer
#   fy-event step    "mapping 9 tokens to Dart accessors"
#   fy-event gate    2 pass "matches node 412:88, 0 hardcoded"
#   fy-event gate    3 awaiting-you "iteration 2 — timing or easing?"
#   fy-event gate    5 skipped "no device available"
#   fy-event done    "QuantityStepper shipped"
#
# Gate statuses: pass · fail · skipped · running · awaiting-you

set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB="$HERE/../hooks/_lib.sh"
[ -f "$LIB" ] || LIB="$HERE/../.cursor/flutteryard/hooks/_lib.sh"
[ -f "$LIB" ] || { echo "fy-event: cannot find hooks/_lib.sh" >&2; exit 0; }
# shellcheck source=/dev/null
. "$LIB"

usage() { sed -n '2,20p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
[ $# -ge 1 ] || usage 64

CMD="$1"; shift

case "$CMD" in
  skill)  [ $# -ge 1 ] || usage 64; fy_event skill.enter "skill=$1" ;;
  agent)  [ $# -ge 1 ] || usage 64; fy_event agent.enter "agent=$1" ;;
  step)   [ $# -ge 1 ] || usage 64; fy_event step "message=$1" ;;
  note)   [ $# -ge 1 ] || usage 64; fy_event note "message=$1" ;;
  done)   fy_event session.end "status=completed" "detail=${1:-}" ;;
  gate)
    [ $# -ge 2 ] || usage 64
    G="$1"; S="$2"; D="${3:-}"
    case "$S" in
      pass|fail|skipped|running|awaiting-you) ;;
      *) echo "fy-event: gate status must be pass|fail|skipped|running|awaiting-you" >&2; exit 64 ;;
    esac
    NAME=""
    case "$G" in
      0) NAME=Static ;; 1) NAME=Widgetbook ;; 2) NAME="Figma parity" ;;
      3) NAME=Device ;; 4) NAME=Behaviour ;;  5) NAME=Performance ;;
      *) echo "fy-event: gate must be 0–5" >&2; exit 64 ;;
    esac
    fy_event gate "gate=$G" "name=$NAME" "status=$S" "source=reported" "detail=$D"
    ;;
  -h|--help) usage 0 ;;
  *) echo "fy-event: unknown command '$CMD'" >&2; usage 64 ;;
esac
