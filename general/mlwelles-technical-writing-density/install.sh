#!/usr/bin/env bash
#
# OPTIONAL convenience installer for the technical-writing-density skill and its
# companion skill, writing-clearly-and-concisely. Both install via openskills.
#
# This script is one option, not a requirement. The README documents the manual
# steps and the individual openskills commands; run those directly if you prefer.
#
# Usage:
#   ./install.sh             Install both skills globally (~/.claude/skills)
#   ./install.sh --project   Install both into the current project (./.claude/skills)
#
# Why two installs: openskills has no dependency mechanism, so the companion
# skill is installed explicitly from its upstream repo. Pinning the upstream
# subpath keeps it tracking the maintained version instead of a stale copy.

set -eo pipefail

SCOPE="--global"
SCOPE_LABEL="globally (~/.claude/skills)"
if [ "${1:-}" = "--project" ]; then
  SCOPE=""
  SCOPE_LABEL="into this project (./.claude/skills)"
fi

if ! command -v openskills >/dev/null 2>&1; then
  echo "error: openskills not found." >&2
  echo "Install it with:  npm install -g openskills" >&2
  echo "Or replace 'openskills' with 'npx openskills' in the commands below." >&2
  exit 1
fi

echo "Installing both skills ${SCOPE_LABEL}."
echo

echo "==> writing-clearly-and-concisely (companion, from softaworks/agent-toolkit)"
openskills install $SCOPE softaworks/agent-toolkit/skills/writing-clearly-and-concisely

echo
echo "==> technical-writing-density (from mlwelles/technical-writing-density)"
openskills install $SCOPE mlwelles/technical-writing-density

cat <<'EOF'

Done. Both skills are installed.

Next steps by tool:
  - Claude Code                       skills auto-load from the skills directory; nothing to do.
  - opencode / Zed / Codex / Cursor   register them in AGENTS.md:  openskills sync
EOF
