#!/usr/bin/env bash
# fy-viewer — open the FlutterYard viewer for a project.
#
#   fy-viewer                 watch the project you are standing in
#   fy-viewer ~/code/app      watch that project
#   fy-viewer --port 4322     when 4321 is taken
#   fy-viewer --no-open       print the URL, don't launch a browser
#
# The viewer reads `.flutteryard/run/events.jsonl` — the stream the hooks
# append to — and renders it as agent state: which gates have settled, what is
# running now, and what is waiting on you. It only ever reads.
#
# This wrapper exists so nobody has to know where FlutterYard was installed,
# and so the viewer runs on the SDK the *project* pins rather than whatever
# `dart` happens to be first on PATH.

set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# shellcheck source=../hooks/_lib.sh
for candidate in "$HERE/../hooks/_lib.sh" "$HERE/../.cursor/flutteryard/hooks/_lib.sh"; do
  [ -f "$candidate" ] && { . "$candidate"; break; }
done

SERVE=""
for candidate in "$HERE/../viewer/serve.dart" "$HERE/viewer/serve.dart"; do
  [ -f "$candidate" ] && { SERVE="$candidate"; break; }
done
if [ -z "$SERVE" ]; then
  echo "fy-viewer: cannot find viewer/serve.dart next to this script." >&2
  exit 70
fi

# The first non-flag argument is the project; everything else goes to serve.dart.
PROJECT=""
PASS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) sed -n '2,15p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    --port) PASS+=("$1" "${2:-}"); shift 2; continue ;;
    -*) PASS+=("$1") ;;
    *)  [ -z "$PROJECT" ] && PROJECT="$1" || PASS+=("$1") ;;
  esac
  shift
done
PROJECT="${PROJECT:-$PWD}"

# Run on the toolchain the project pins — fvm-aware, same rule as every hook.
if command -v dart_cmd >/dev/null 2>&1; then
  DART=$(dart_cmd "$PROJECT")
else
  command -v dart >/dev/null 2>&1 && DART=dart || DART=""
fi

if [ -z "$DART" ]; then
  echo "fy-viewer: no Dart SDK found." >&2
  echo "  The viewer is dart:io only — any Flutter or Dart install will do." >&2
  exit 70
fi

exec $DART run "$SERVE" "$PROJECT" ${PASS+"${PASS[@]}"}
