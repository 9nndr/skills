#!/usr/bin/env bash
set -e

OUT_DIR="copilot"
OUT="$OUT_DIR/copilot-instructions.md"

mkdir -p "$OUT_DIR"

./scripts/build-generic.sh >/dev/null

cp generic/kmp-guide.md "$OUT"

echo "Built: $OUT"
echo "Copy to <project>/.github/copilot-instructions.md"