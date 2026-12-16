#!/usr/bin/env bash
set -euo pipefail

# Links all skills in this repo to a target directory (flat symlinks).
# Usage: ./link-skills.sh [target-dir]
# Default target: ~/.claude/skills

REPO="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$HOME/.claude/skills}"

mkdir -p "$DEST"

find "$REPO/skills" -name SKILL.md -not -path '*/node_modules/*' -not -path '*/.venv/*' -not -path '*/references/*' -print0 |
while IFS= read -r -d '' skill_md; do
  src="$(dirname "$skill_md")"
  name="$(basename "$src")"
  target="$DEST/$name"

  if [ -e "$target" ] && [ ! -L "$target" ]; then
    echo "SKIP $name (real dir exists at $target, not overwriting)"
    continue
  fi

  ln -sfn "$src" "$target"
  echo "linked $name -> $src"
done
