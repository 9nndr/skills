#!/usr/bin/env bash
# PostToolUse(Write|Edit) — advisory: a new widget with no Widgetbook story is unverifiable.
#
# Advisory, never blocking. It cannot know that the story is coming in the next
# tool call. Its job is to make "I'll add the story later" impossible to forget,
# because later never arrives.

set -uo pipefail
# shellcheck source=_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

PAYLOAD=$(cat)
FILE=$(hook_file_path "$PAYLOAD") || exit 0

[ -f "$FILE" ] || exit 0
case "$FILE" in *.dart) ;; *) exit 0 ;; esac
# Skip the things that are themselves stories, tests, or generated.
case "$FILE" in
  *.stories.dart|*_test.dart|*.g.dart|*.freezed.dart|*.gr.dart|*/test/*|*/build/*|*/.dart_tool/*)
    exit 0 ;;
esac

# Only widgets. This is the cheap structural check — good enough for an advisory.
# `_?[A-Z]` so private widgets are seen too: under one-widget-per-file they are
# unreachable and must be surfaced, not silently exempted.
WIDGETS=$(grep -oE 'class +(_?[A-Z][A-Za-z0-9_]*) +extends +(StatelessWidget|StatefulWidget|ConsumerWidget|ConsumerStatefulWidget|HookWidget|HookConsumerWidget|StatefulHookConsumerWidget)' "$FILE" 2>/dev/null \
  | awk '{print $2}' | sort -u)
[ -n "$WIDGETS" ] || exit 0

ROOT=$(find_package_root "$FILE") || exit 0
DIR=$(dirname "$FILE")
BASE=$(basename "$FILE" .dart)

# v4: sibling <name>.stories.dart
[ -f "$DIR/$BASE.stories.dart" ] && exit 0

# v3: any @UseCase in the repo whose `type:` names one of these widgets.
MISSING=""
for W in $WIDGETS; do
  # No private-widget exemption. Under one-widget-per-file (widget-structure.sh)
  # a private widget alone in its file is unreachable, so every widget that
  # survives is public and catalogueable. Skipping them here would leave this
  # advisory silent about exactly the widgets widget-gate.sh then fails at Stop.
  if grep -rlE "UseCase\(" --include='*.dart' "$ROOT" 2>/dev/null \
     | xargs grep -lE "type: *${W}\b" 2>/dev/null | grep -q .; then
    continue
  fi
  MISSING="$MISSING $W"
done

[ -n "$MISSING" ] || exit 0

fy_event note "hook=require-story-for-widget" "target=$(basename "$FILE")" \
  "gate=1" "message=no Widgetbook story for:$MISSING"

advise "FlutterYard: no Widgetbook story found for:$MISSING  ($(basename "$FILE"))

Gate 1 requires every widget to have a story before it counts as done:
  • Widgetbook v4 → create $BASE.stories.dart beside the widget
  • Widgetbook v3 → add an @UseCase builder (set designLink: if it came from Figma)

Then cover the states that break layouts — longest text, empty, loading/error — and add the
golden + meetsGuideline assertions. Run \`flutteryard:widgetbook\` if you need the project's exact API.

Advisory only — but the widget gate checks the same thing when you try to finish,
and refuses. Better to catalogue it now than to be sent back at the end."
