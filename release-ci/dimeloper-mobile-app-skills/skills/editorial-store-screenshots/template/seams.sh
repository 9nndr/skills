#!/usr/bin/env bash
# Print every phone and lifted card's margins against its panel, read from deck.html?measure=1.
#   ./seams.sh [lang]
# CROSSES   = runs over a seam. Fine only if it is a deliberate continuation (>100 px and some UI on each side).
# TOO-CLOSE = within 40 px of a side edge it does not cross. Move it.
# Exits 1 if anything is TOO-CLOSE.
set -euo pipefail
cd "$(dirname "$0")"
source ./_chrome.sh
lang="${1:-en}"
N=$(sed -n 's/.*--n:\([0-9]*\);.*/\1/p' deck.html | head -1)
report=$("$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --virtual-time-budget=15000 \
  --window-size=$((N * 1320)),2868 --dump-dom "file://$PWD/deck.html?lang=$lang&measure=1" 2>/dev/null |
  sed -n '/<pre id="measure">/,/<\/pre>/p' | sed -e 's/<pre id="measure">//' -e 's/<\/pre>.*//')
[ -n "$report" ] || { echo "No measurements came back. Does deck.html load?" >&2; exit 1; }
echo "$report"
! grep -q TOO-CLOSE <<<"$report"
