#!/usr/bin/env bash
set -e

SKILL_NAME="kmp-clean-architecture"

echo "Removing $SKILL_NAME from all known locations..."

rm -rf "$HOME/.claude/skills/$SKILL_NAME"     2>/dev/null && echo "✓ Claude Code"      || true
rm -rf "$HOME/.copilot/skills/$SKILL_NAME"    2>/dev/null && echo "✓ Copilot CLI"      || true
rm -rf "$HOME/.codex/skills/$SKILL_NAME"      2>/dev/null && echo "✓ Codex CLI"        || true
rm -rf "$HOME/.cursor/skills/$SKILL_NAME"     2>/dev/null && echo "✓ Cursor (global skill)" || true
rm -rf "$HOME/.gemini/skills/$SKILL_NAME"     2>/dev/null && echo "✓ Gemini CLI (Legacy)" || true
rm -rf "$HOME/.gemini/config/skills/$SKILL_NAME" 2>/dev/null && echo "✓ Antigravity (legacy path)" || true
rm -rf "$HOME/.gemini/antigravity/skills/$SKILL_NAME" 2>/dev/null && echo "✓ Antigravity" || true
rm -f  "$HOME/.config/aider/kmp-guide.md"     2>/dev/null && echo "✓ Aider"            || true
rm -f  ".cursor/rules/kmp-clean-architecture.mdc" 2>/dev/null && echo "✓ Cursor (project)"       || true
rm -f  "$HOME/.cursor/rules/kmp-clean-architecture.mdc" 2>/dev/null && echo "✓ Cursor (global)"  || true
rm -f  ".github/copilot-instructions.md"      2>/dev/null && echo "✓ GitHub Copilot"   || true
rm -f  ".windsurfrules"                       2>/dev/null && echo "✓ Windsurf"         || true
rm -f  "kmp-guide.md"                         2>/dev/null && echo "✓ Generic"          || true

if [ -f "$HOME/.codex/AGENTS.md" ] && grep -q "<!-- KMP Clean Architecture Skill -->" "$HOME/.codex/AGENTS.md"; then
    awk '/<!-- KMP Clean Architecture Skill -->/{skip=1;next} /<!-- End KMP Skill -->/{skip=0;next} !skip' \
        "$HOME/.codex/AGENTS.md" > "$HOME/.codex/AGENTS.md.tmp"
    mv "$HOME/.codex/AGENTS.md.tmp" "$HOME/.codex/AGENTS.md"
    echo "✓ Codex CLI (stripped block from AGENTS.md)"
fi

echo
echo "Uninstall complete."