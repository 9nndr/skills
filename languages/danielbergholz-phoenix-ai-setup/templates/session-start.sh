#!/usr/bin/env bash
set -euo pipefail

cd "${CLAUDE_PROJECT_DIR:-$(pwd)}"

if [ ! -d deps ] || [ ! -d _build ]; then
  echo "This checkout may need bootstrap. Configure its databases, then run mix setup explicitly."
fi
