#!/usr/bin/env bash
set -e

mkdir -p generic
OUT="generic/kmp-guide.md"

{
  # Strip YAML frontmatter (skill-specific metadata) from SKILL.md
  awk 'NR==1 && /^---$/ {infm=1; next} infm && /^---$/ {infm=0; next} !infm' kmp-clean-architecture/SKILL.md
  echo ""
  echo "## Reference Documents"
  echo ""
  for f in kmp-clean-architecture/reference/*.md; do
    if [ -s "$f" ]; then
      echo "### $(basename "$f" .md)"
      echo ""
      cat "$f"
      echo ""
    fi
  done
  
  echo "## Templates"
  echo ""
  # Find all templates recursively
  find kmp-clean-architecture/templates -type f -name "*.md" | sort | while read -r f; do
    if [ -s "$f" ]; then
      echo "### $(basename "$f" .md)"
      echo ""
      cat "$f"
      echo ""
    fi
  done

  echo "## Checklists"
  echo ""
  for f in kmp-clean-architecture/checklists/*.md; do
    if [ -s "$f" ]; then
      echo "### $(basename "$f" .md)"
      echo ""
      cat "$f"
      echo ""
    fi
  done
} > "$OUT"

echo "Built: $OUT"
