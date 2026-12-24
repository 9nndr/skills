#!/usr/bin/env bash
# Render deck.html (one N x 1320 by 2868 stage per language) and slice it into N panels of 1320 x 2868.
#   ./render.sh            -> every language in LANGS
#   ./render.sh en de      -> just those
# Output: exports/<lang>/01..0N.png (no alpha, ready for upload), plus strip.png and search-thumb.png for review.
# Needs Chrome or Chromium (headless) and ImageMagick 7 (magick).
set -euo pipefail
cd "$(dirname "$0")"
source ./_chrome.sh
N=$(sed -n 's/.*--n:\([0-9]*\);.*/\1/p' deck.html | head -1)
LANGS=("$@"); [ ${#LANGS[@]} -gt 0 ] || LANGS=(en)
for lang in "${LANGS[@]}"; do
  [ -d "captures/$lang" ] || { echo "$lang: no captures/$lang/" >&2; exit 1; }
  out="exports/$lang"; rm -rf "${out:?}"; mkdir -p "$out"
  # The virtual-time budget lets the web fonts load. Without it the strip renders in a fallback font
  # and still looks plausible, so check the italic in the result.
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --allow-file-access-from-files --virtual-time-budget=15000 \
    --window-size=$((N * 1320)),2868 --screenshot="$PWD/$out/stage.png" "file://$PWD/deck.html?lang=$lang" 2>/dev/null
  got=$(magick identify -format %w "$out/stage.png")
  [ "$got" = "$((N * 1320))" ] || { echo "$lang: stage is $got px wide, want $((N * 1320))" >&2; exit 1; }
  for i in $(seq 1 "$N"); do
    magick "$out/stage.png" -crop "1320x2868+$(( (i - 1) * 1320 ))+0" +repage -alpha off "$out/$(printf %02d "$i").png"
  done
  # Review aids: the strip with store-like gaps, and the first three at search-result size (110 px wide).
  magick "$out"/[0-9][0-9].png -resize 440x -bordercolor '#E9E9EB' -border 14 +append "$out/strip.png"
  magick "$out"/0[1-3].png -resize 110x -bordercolor white -border 4 +append "$out/search-thumb.png"
  rm "$out/stage.png"
  echo "$lang: $out"
done
