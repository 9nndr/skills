#!/usr/bin/env bash
set -e

OUT_DIR="cursor"
OUT="$OUT_DIR/kmp-clean-architecture.mdc"

mkdir -p "$OUT_DIR"

./scripts/build-generic.sh >/dev/null

{
cat <<'HEADER'
---
description: KMP + Clean Architecture scaffolding, feature adding, Koin/Ktor/SqlDelight/Firebase/SKIE. Triggers on Kotlin Multiplatform, KMM, shared module, expect/actual, Compose Multiplatform.
globs:
  - "**/*.kt"
  - "**/*.kts"
  - "**/*.sq"
  - "**/libs.versions.toml"
alwaysApply: false
---

HEADER
cat generic/kmp-guide.md
} > "$OUT"

echo "Built: $OUT"