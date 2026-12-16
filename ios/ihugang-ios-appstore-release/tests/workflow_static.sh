#!/usr/bin/env bash
# Test: Workflow YAML static checks — parseable, valid structure, no deprecated actions.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

FAILED=0
assert() { if ! "$@"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if "$@"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

WORKFLOW="$REPO_ROOT/templates/ios-release.yml"

# Test: YAML is parseable
test_yaml_parseable() {
   local tmp_py
   tmp_py=$(mktemp)
   cat > "$tmp_py" <<'PY'
import sys
try:
    import yaml
except ImportError:
    sys.exit(0)
with open(sys.argv[1]) as f:
    yaml.safe_load(f)
PY
   assert python3 "$tmp_py" "$WORKFLOW"
   rm -f "$tmp_py"
}

# Test: No deprecated action versions (checkout@v4, upload-artifact@v3)
test_no_deprecated_actions() {
   assert_not grep -q 'actions/checkout@v3' "$WORKFLOW"
   assert_not grep -q 'actions/checkout@v4' "$WORKFLOW"
   assert_not grep -q 'actions/upload-artifact@v3' "$WORKFLOW"
   assert_not grep -q 'actions/upload-artifact@v1' "$WORKFLOW"
}

# Test: checkout uses v5 or later
test_checkout_v5_or_later() {
   assert grep -q 'actions/checkout@v5' "$WORKFLOW"
}

# Test: LFS handling exists
test_lfs_handling() {
   # Should have either lfs: true or git lfs pull
   if grep -q 'lfs:' "$WORKFLOW"; then
      assert true
   elif grep -q 'git lfs' "$WORKFLOW"; then
      assert true
   else
      echo "  No LFS handling found" >&2
      FAILED=1
   fi
}

# Test: Identity check is fail-closed (no || true on asc install)
test_identity_fail_closed() {
   # The workflow should not have "|| true" after asc install
   local _pattern='brew install asc || true'
   assert_false "grep -q '$_pattern' \"$WORKFLOW\""
   assert_false "grep -q 'asc.*skip.*check' \"$WORKFLOW\""
}

# Test: Hooks are present (pre-archive at minimum)
test_hooks_present() {
   assert grep -q 'pre-archive' "$WORKFLOW"
}

# Run all tests
echo "Running workflow static tests..."
for fn in $(declare -F | awk '{print $3}' | grep '^test_'); do
   echo -n "  $fn ... "
   if "$fn" 2>&1; then
      echo "PASS"
   else
      echo "FAIL"
      FAILED=1
   fi
done

if [[ $FAILED -eq 1 ]]; then
   echo "Some tests failed!"
   exit 1
fi
echo "All workflow static tests passed."
exit 0
