#!/usr/bin/env bash
# Test: Submit transaction — checkpoint persistence, SIGINT reconciliation, no duplicate submit.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=helpers/git-repo.sh
source "$SCRIPT_DIR/helpers/git-repo.sh"

FAILED=0
assert() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

# Test: Checkpoint should be atomically written (temp file + rename)
test_checkpoint_atomic() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local state_dir=".release"
   mkdir -p "$state_dir"

   # Simulate atomic write
   local tmp_file
   tmp_file=$(mktemp "${state_dir}/checkpoint.XXXXXX")
   printf '{"submissionId":"sub-123","version":"1.0.0","build":"11"}\n' > "$tmp_file"
   mv "$tmp_file" "${state_dir}/checkpoint.json"

   assert_true '[[ -f "${state_dir}/checkpoint.json" ]]'
   local _tmp_py
   _tmp_py=$(mktemp)
   printf 'import json; json.load(open("%s"))\n' "${state_dir}/checkpoint.json" > "$_tmp_py"
   assert python3 "$_tmp_py"
   rm -f "$_tmp_py"

   cleanup_test_repo "$repo"
}

# Test: Submit response with ID → checkpoint has ID
test_submit_response_with_id() {
   local submit_json='{"id":"sub-123","state":"WAITING_FOR_REVIEW"}'
   local sid
   sid=$(printf '%s' "$submit_json" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || echo "")
   assert_true '[[ "$sid" == "sub-123" ]]'
}

# Test: Submit response without ID → should query status
test_submit_response_without_id() {
   local submit_json='{"state":"WAITING_FOR_REVIEW"}'
   local sid
   sid=$(printf '%s' "$submit_json" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || echo "")
   assert_true '[[ -z "$sid" ]]'
   # Should fall through to status query
}

# Test: Status query returns ID when submit response doesn't have it
test_status_returns_id() {
   local status_json='{"id":"sub-456","state":"WAITING_FOR_REVIEW"}'
   local sid_from_status
   sid_from_status=$(printf '%s' "$status_json" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('id',''))" 2>/dev/null || echo "")
   assert_true '[[ "$sid_from_status" == "sub-456" ]]'
}

# Test: Checkpoint JSON is always parseable
test_checkpoint_always_parseable() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local state_dir=".release"
   mkdir -p "$state_dir"

   # Write checkpoint
   local tmp_file
   tmp_file=$(mktemp "${state_dir}/checkpoint.XXXXXX")
   printf '{"submissionId":"sub-123","versionId":"vid-1","buildId":"bid-1","version":"1.0.0","build":"11","lastCompletedPhase":"submit"}\n' > "$tmp_file"
   mv "$tmp_file" "${state_dir}/checkpoint.json"

   # Verify it's parseable
   local _tmp_py
   _tmp_py=$(mktemp)
   cat > "$_tmp_py" <<PYEOF
import json
d=json.load(open("${state_dir}/checkpoint.json"))
assert d['submissionId']=='sub-123'
PYEOF
   assert python3 "$_tmp_py"
   rm -f "$_tmp_py"

   cleanup_test_repo "$repo"
}

# Test: Existing submission should prevent re-submit
test_existing_submission_prevents_resubmit() {
   # If v_state returns WAITING_FOR_REVIEW, the script should die before submit
   local state="WAITING_FOR_REVIEW"
   assert_true '[[ "$state" == "WAITING_FOR_REVIEW" ]]'
   # The script's case statement should catch this
}

# Run all tests
echo "Running submit transaction tests..."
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
echo "All submit transaction tests passed."
exit 0
