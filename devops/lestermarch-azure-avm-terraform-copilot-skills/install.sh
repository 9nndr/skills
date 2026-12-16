#!/usr/bin/env bash
# Install the AVM Terraform Copilot skills and agent to ~/.copilot/
set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DEST_SKILLS="$HOME/.copilot/skills"
DEST_AGENTS="$HOME/.copilot/agents"

mkdir -p "$DEST_SKILLS" "$DEST_AGENTS"

echo "Installing AVM Terraform skills to $DEST_SKILLS"
for skill_dir in "$SCRIPT_DIR/skills"/*/; do
  name="$(basename "$skill_dir")"
  rm -rf "$DEST_SKILLS/$name"
  cp -R "$skill_dir" "$DEST_SKILLS/$name"
  echo "  + $name"
done

echo "Installing AVM Terraform agent to $DEST_AGENTS"
cp "$SCRIPT_DIR/agents/avm-tf.agent.md" "$DEST_AGENTS/avm-tf.agent.md"
echo "  + avm-tf"

echo "Done. Launch with: copilot --agent avm-tf"
