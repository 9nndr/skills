#!/usr/bin/env bash
set -eu

# Rebuild the Codex plugin's skill snapshot from the canonical skill source.
# Codex plugins expect skills at <plugin>/skills/<name>/SKILL.md and are copied
# into a cache on install, so the plugin folder must be self-contained — a
# committed snapshot (same convention as generic/cursor/copilot variants).

SKILL_NAME="kmp-clean-architecture"
SRC_DIR="kmp-clean-architecture"
PLUGIN_SKILLS_DIR="plugins/$SKILL_NAME/skills"

mkdir -p "$PLUGIN_SKILLS_DIR"
rm -rf "${PLUGIN_SKILLS_DIR:?}/$SKILL_NAME"
cp -r "$SRC_DIR" "$PLUGIN_SKILLS_DIR/$SKILL_NAME"

echo "Built: $PLUGIN_SKILLS_DIR/$SKILL_NAME (Codex plugin snapshot)"
