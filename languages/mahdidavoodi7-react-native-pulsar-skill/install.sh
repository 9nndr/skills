#!/usr/bin/env bash
# Install the react-native-pulsar skill for Claude Code (CLI, desktop app, or the VS Code extension).
#
#   ./install.sh                     -> user scope:    ~/.claude/skills/react-native-pulsar
#   ./install.sh /path/to/your-app   -> project scope: /path/to/your-app/.claude/skills/react-native-pulsar
#   ./install.sh --link [path]       -> symlink this checkout instead of copying (handy while editing)
#
# Project scope is usually the better choice for a React Native codebase: commit
# .claude/skills/react-native-pulsar and everyone on the team gets it.

set -euo pipefail

SKILL_NAME="react-native-pulsar"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

LINK=0
TARGET=""
for arg in "$@"; do
  case "$arg" in
    --link) LINK=1 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) TARGET="$arg" ;;
  esac
done

if [ ! -f "$SRC/SKILL.md" ]; then
  echo "Run this from a checkout of the react-native-pulsar-skill repo (SKILL.md not found next to install.sh)." >&2
  exit 1
fi

if [ -n "$TARGET" ]; then
  [ -d "$TARGET" ] || { echo "Project directory not found: $TARGET" >&2; exit 1; }
  DEST_ROOT="$(cd "$TARGET" && pwd)/.claude/skills"
  SCOPE="project ($TARGET)"
else
  DEST_ROOT="$HOME/.claude/skills"
  SCOPE="user"
fi
DEST="$DEST_ROOT/$SKILL_NAME"

mkdir -p "$DEST_ROOT"
if [ -e "$DEST" ] || [ -L "$DEST" ]; then
  echo "Replacing existing $DEST"
  rm -rf "$DEST"
fi

if [ "$LINK" = 1 ]; then
  ln -s "$SRC" "$DEST"
  echo "Linked $SKILL_NAME ($SCOPE scope): $DEST -> $SRC"
else
  mkdir -p "$DEST"
  # Only the files the skill needs at runtime — not the README, evals, or git metadata.
  cp "$SRC/SKILL.md" "$DEST/"
  cp -R "$SRC/references" "$SRC/scripts" "$SRC/assets" "$DEST/"
  chmod +x "$DEST/scripts/"*.py
  echo "Installed $SKILL_NAME ($SCOPE scope) to $DEST"
fi

echo
if command -v python3 >/dev/null 2>&1; then
  echo "Checking the bundled scripts run..."
  python3 "$DEST/scripts/find_preset.py" "payment" -n 1 \
    || echo "  (find_preset.py failed — check that python3 can read assets/presets.json)"
else
  echo "python3 not found on PATH. The skill still loads, but find_preset.py and"
  echo "check_pattern.py won't run until python3 is available."
fi

echo
echo "Done. Start a new Claude Code session (or reload the VS Code window) and try:"
echo "  \"add haptics to this button with pulsar\"   or   /$SKILL_NAME"
