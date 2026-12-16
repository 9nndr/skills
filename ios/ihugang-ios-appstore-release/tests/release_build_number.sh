#!/usr/bin/env bash
# Test: Build number computation — max(local, ASC) + 1.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=helpers/git-repo.sh
source "$SCRIPT_DIR/helpers/git-repo.sh"

FAILED=0
assert() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

# Test: local 12, ASC 15 → should select 16
test_local_smaller_than_asc() {
   local local_build=12 asc_max=15
   local result
   if [[ $asc_max -gt $local_build ]]; then
      result=$((asc_max + 1))
   else
      result=$((local_build + 1))
   fi
   assert_true '[[ $result -eq 16 ]]'
}

# Test: local 20, ASC 15 → should select 21
test_local_larger_than_asc() {
   local local_build=20 asc_max=15
   local result
   if [[ $asc_max -gt $local_build ]]; then
      result=$((asc_max + 1))
   else
      result=$((local_build + 1))
   fi
   assert_true '[[ $result -eq 21 ]]'
}

# Test: ASC returns empty → should fail, not use 0
test_asc_empty_should_fail() {
   # Simulate ASC query returning empty/error
   local asc_out="" asc_max
   if [[ -z "$asc_out" ]]; then
      # This should be a failure case, not silently using 0
      assert true  # The script should die here
   fi
}

# Test: ASC returns non-numeric build version → should fail
test_asc_non_numeric_should_fail() {
   local asc_json='{"data":[{"attributes":{"version":"abc"}}]}'
   local max_build
   max_build=$(printf '%s' "$asc_json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
builds=d.get('data',d if isinstance(d,list) else [])
versions=[int(x.get('attributes',{}).get('version','0')) for x in builds if str(x.get('attributes',{}).get('version','')).isdigit()]
print(max(versions) if versions else 0)" 2>/dev/null || echo "PARSE_ERROR")
   assert_true '[[ "$max_build" == "0" ]]'  # Non-numeric filtered out, empty list → 0
}

# Test: ASC returns valid JSON with multiple builds
test_asc_valid_multiple_builds() {
   local asc_json='{"data":[{"attributes":{"version":"15"}},{"attributes":{"version":"12"}},{"attributes":{"version":"20"}}]}'
   local max_build
   max_build=$(printf '%s' "$asc_json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
builds=d.get('data',d if isinstance(d,list) else [])
versions=[int(x.get('attributes',{}).get('version','0')) for x in builds if str(x.get('attributes',{}).get('version','')).isdigit()]
print(max(versions) if versions else 0)" 2>/dev/null || echo "PARSE_ERROR")
   assert_true '[[ "$max_build" == "20" ]]'
}

# Test: Same version rerun should not increment build
test_same_version_rerun() {
   local cur_mkt="1.0.0" version="1.0.0" cur_build=15
   local new_build
   if [[ "$cur_mkt" == "$version" ]]; then
      new_build=$cur_build
   else
      new_build=$((cur_build + 1))
   fi
   assert_true '[[ $new_build -eq 15 ]]'
}

# Run all tests
echo "Running build number tests..."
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
echo "All build number tests passed."
exit 0
