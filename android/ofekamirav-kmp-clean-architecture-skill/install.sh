#!/usr/bin/env bash
set -eu

SKILL_NAME="kmp-clean-architecture"
SRC_DIR="kmp-clean-architecture"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

MODE="global"
if [ "${1:-}" = "--project" ]; then
  MODE="project"
fi

echo "Building guides and rules..."
(
  cd "$SCRIPT_DIR"
  ./scripts/build-generic.sh
  ./scripts/build-cursor.sh
  ./scripts/build-copilot.sh
  ./scripts/build-codex-plugin.sh
)

# ---------------------------------------------------------------------------
# --project: install the skill into the CURRENT repo's .claude/skills/ so
# cloud/web sessions and anyone who clones the repo get it. Guard against
# running inside the skill repo itself (would copy the skill into itself).
# ---------------------------------------------------------------------------
if [ "$MODE" = "project" ]; then
  if [ "$(pwd)" = "$SCRIPT_DIR" ]; then
    echo "✗ --project must run from your app repo, not from the skill repo itself."
    echo "  cd <your-app-repo> && $SCRIPT_DIR/install.sh --project"
    exit 1
  fi
  echo "Installing $SKILL_NAME into $(pwd)/.claude/skills/ ..."
  mkdir -p .claude/skills
  rm -rf ".claude/skills/$SKILL_NAME"
  cp -r "$SCRIPT_DIR/$SRC_DIR" ".claude/skills/$SKILL_NAME"
  echo "✓ Project skill installed at .claude/skills/$SKILL_NAME"
  echo "  Commit it so Claude Code web/cloud sessions and teammates pick it up."
  exit 0
fi

echo "Installing $SKILL_NAME to active AI assistants..."

# 1. Claude Code
mkdir -p "$HOME/.claude/skills"
rm -rf "$HOME/.claude/skills/$SKILL_NAME"
cp -r "$SCRIPT_DIR/$SRC_DIR" "$HOME/.claude/skills/$SKILL_NAME"
echo "✓ Claude Code"

# 2. Antigravity (global skills — available in Antigravity IDE/CLI everywhere)
mkdir -p "$HOME/.gemini/antigravity/skills"
rm -rf "$HOME/.gemini/antigravity/skills/$SKILL_NAME"
cp -r "$SCRIPT_DIR/$SRC_DIR" "$HOME/.gemini/antigravity/skills/$SKILL_NAME"
# clean up legacy wrong path from older installer versions
rm -rf "$HOME/.gemini/config/skills/$SKILL_NAME"
echo "✓ Antigravity"

# 3. Copilot CLI
mkdir -p "$HOME/.copilot/skills"
rm -rf "$HOME/.copilot/skills/$SKILL_NAME"
cp -r "$SCRIPT_DIR/$SRC_DIR" "$HOME/.copilot/skills/$SKILL_NAME"
echo "✓ Copilot CLI"

# 4. Codex CLI
mkdir -p "$HOME/.codex/skills"
rm -rf "$HOME/.codex/skills/$SKILL_NAME"
cp -r "$SCRIPT_DIR/$SRC_DIR" "$HOME/.codex/skills/$SKILL_NAME"
echo "✓ Codex CLI"

# 5. Cursor (Global) — legacy .mdc rule, kept for backward compatibility
mkdir -p "$HOME/.cursor/rules"
cp "$SCRIPT_DIR/cursor/kmp-clean-architecture.mdc" "$HOME/.cursor/rules/"
echo "✓ Cursor (global rule)"

# 6. Cursor (Global) — new skills standard (SKILL.md + resources)
mkdir -p "$HOME/.cursor/skills"
rm -rf "$HOME/.cursor/skills/$SKILL_NAME"
cp -r "$SCRIPT_DIR/$SRC_DIR" "$HOME/.cursor/skills/$SKILL_NAME"
echo "✓ Cursor (global skill)"

# 7-9. Project-level copies — skip when running inside the skill repo itself,
# otherwise stale build snapshots get committed into this repo.
if [ "$(pwd)" = "$SCRIPT_DIR" ]; then
  echo "↷ Skipping project-level copies (running inside the skill repo)."
  echo "  To install into an app repo (checked-in, works in cloud/web sessions):"
  echo "    cd <your-app-repo> && $SCRIPT_DIR/install.sh --project"
  echo "  Or copy individual variants manually:"
  echo "    cursor/kmp-clean-architecture.mdc  -> <project>/.cursor/rules/"
  echo "    copilot/copilot-instructions.md    -> <project>/.github/"
  echo "    generic/kmp-guide.md               -> <project>/kmp-guide.md"
else
  # 7. Cursor (Project)
  mkdir -p .cursor/rules
  cp "$SCRIPT_DIR/cursor/kmp-clean-architecture.mdc" .cursor/rules/
  echo "✓ Cursor (project)"

  # 8. GitHub Copilot (Project)
  mkdir -p .github
  cp "$SCRIPT_DIR/copilot/copilot-instructions.md" .github/
  echo "✓ GitHub Copilot"

  # 9. Generic (Local guide)
  cp "$SCRIPT_DIR/generic/kmp-guide.md" ./kmp-guide.md
  echo "✓ Generic (local guide)"
fi

echo
echo "Installation complete."
