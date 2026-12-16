#!/usr/bin/env bash
# Manual/offline installer. The recommended way to install this repo is:
#   npx skills add manish1803/nextjs-fullstack-skills
#   npx skills add manish1803/nextjs-fullstack-skills --skill nextjs-architecture
# This script is a fallback for environments without npx/Node, or for
# scripted/CI installs straight from a local clone.
#
# Installs this skill repository as GLOBAL skills for Google Antigravity,
# and optionally symlinks the same source into other agentic tools so
# there is exactly one set of skills to maintain.
#
# Usage:
#   chmod +x install.sh
#   ./install.sh                 # installs for Antigravity only
#   ./install.sh --all           # also symlinks for Claude Code, Cursor, and ~/.agents/skills

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
ANTIGRAVITY_SKILLS="$HOME/.gemini/antigravity/skills"

echo "Installing skills globally for Google Antigravity -> $ANTIGRAVITY_SKILLS"
mkdir -p "$ANTIGRAVITY_SKILLS"

# Copy every skill folder (two levels deep inside skills/: category/skill-name) into the flat Antigravity skills dir
find "$REPO_DIR" -mindepth 2 -maxdepth 2 -type d | while read -r skill_dir; do
  name="$(basename "$skill_dir")"
  # skip the category folders themselves (only copy actual skill dirs, which contain SKILL.md)
  if [ -f "$skill_dir/SKILL.md" ]; then
    echo "  + $name"
    rm -rf "${ANTIGRAVITY_SKILLS:?}/$name"
    cp -r "$skill_dir" "$ANTIGRAVITY_SKILLS/"
  fi
done

echo "Done. $(find "$ANTIGRAVITY_SKILLS" -maxdepth 1 -mindepth 1 -type d | wc -l | tr -d ' ') skills installed."

if [[ "${1:-}" == "--all" ]]; then
  echo ""
  echo "Linking the same skills into other tools..."

  link_if_missing() {
    local target="$1"
    local label="$2"
    mkdir -p "$(dirname "$target")"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      echo "  ! $label already exists at $target and is not a symlink — skipping (merge manually if needed)."
    else
      rm -rf "$target"
      ln -s "$ANTIGRAVITY_SKILLS" "$target"
      echo "  + $label -> $target"
    fi
  }

  link_if_missing "$HOME/.claude/skills" "Claude Code"
  link_if_missing "$HOME/.cursor/skills" "Cursor"
  link_if_missing "$HOME/.agents/skills" "Cross-tool convention (~/.agents/skills)"
fi

echo ""
echo "For a single project instead of global install, copy individual skill folders into:"
echo "  <project-root>/.agents/skills/<skill-name>/"
