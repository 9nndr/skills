#!/usr/bin/env bash
# Test runner for ios-appstore-release test suite.
# Works with or without Bats. If Bats is available, runs .bats files.
# Otherwise, runs .sh test files directly.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
export REPO_ROOT

# Try Bats first
if command -v bats >/dev/null 2>&1; then
   echo "Running Bats test suite..."
   bats "$SCRIPT_DIR"/*.bats
   exit $?
fi

# Fallback: run each .sh test file
echo "Bats not found; running standalone tests..."
PASS=0
FAIL=0
FAILED_TESTS=()

for test_file in "$SCRIPT_DIR"/*.sh; do
   [[ -f "$test_file" ]] || continue
   [[ "$(basename "$test_file")" == "run.sh" ]] && continue
   [[ "$(basename "$test_file")" == "helpers" ]] && continue

   echo -n "  $(basename "$test_file") ... "
   if bash "$test_file" 2>&1; then
      echo "PASS"
      PASS=$((PASS + 1))
   else
      echo "FAIL"
      FAIL=$((FAIL + 1))
      FAILED_TESTS+=("$(basename "$test_file")")
   fi
done

echo ""
echo "Results: ${PASS} passed, ${FAIL} failed"
if [[ $FAIL -gt 0 ]]; then
   echo "Failed tests: ${FAILED_TESTS[*]}"
   exit 1
fi
exit 0
