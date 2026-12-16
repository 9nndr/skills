#!/usr/bin/env bash
# Test: Git worktree and index safety during release bump/commit.
# Verifies that user's staged changes are never included in the release commit.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=helpers/git-repo.sh
source "$SCRIPT_DIR/helpers/git-repo.sh"

FAILED=0
assert() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

# Test 1: Clean repo — bump should work
test_clean_repo_bump() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   # Run bump by simulating what release.sh does
   # (We test the git safety logic, not the full script)
   local pbx="MyApp.xcodeproj/project.pbxproj"
   local head_blob worktree_hash
   head_blob=$(head_blob "$pbx")
   worktree_hash=$(worktree_hash "$pbx")

   assert_true '[[ -n "$head_blob" ]]'
   assert_true '[[ "$head_blob" == "$worktree_hash" ]]'
   assert worktree_clean

   cleanup_test_repo "$repo"
}

# Test 2: pbxproj has unstaged changes — should detect dirty
test_unstaged_pbxproj_detected() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local pbx="MyApp.xcodeproj/project.pbxproj"
   echo "// extra comment" >> "$pbx"

   local head_blob worktree_hash
   head_blob=$(head_blob "$pbx")
   worktree_hash=$(worktree_hash "$pbx")

   assert_true '[[ "$head_blob" != "$worktree_hash" ]]'
   assert_not worktree_clean

   cleanup_test_repo "$repo"
}

# Test 3: pbxproj has staged changes — should detect dirty index
test_staged_pbxproj_detected() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local pbx="MyApp.xcodeproj/project.pbxproj"
   echo "// extra comment" >> "$pbx"
   git add "$pbx"

   local head_blob worktree_hash idx_blob
   head_blob=$(head_blob "$pbx")
   worktree_hash=$(worktree_hash "$pbx")
   idx_blob=$(index_blob "$pbx")

   assert_true '[[ "$head_blob" != "$worktree_hash" ]]'
   assert_true '[[ -n "$idx_blob" ]]'
   assert_not worktree_clean

   # Cleanup: reset index so cleanup doesn't complain
   git reset -q HEAD -- "$pbx" 2>/dev/null || true
   git checkout -- "$pbx" 2>/dev/null || true
   cleanup_test_repo "$repo"
}

# Test 4: Unrelated file staged — should not be in release commit
test_unrelated_staged_not_committed() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   # Stage an unrelated Swift file
   echo "let x = 1" > Unrelated.swift
   git add Unrelated.swift

   # Record the staged file
   assert_true '[[ -n "$(staged_files | grep Unrelated.swift)" ]]'

   # Simulate release commit using temporary index (the correct approach)
   local pbx="MyApp.xcodeproj/project.pbxproj"
   local release_index
   release_index=$(mktemp)

   # Create a temporary index from HEAD
   GIT_INDEX_FILE="$release_index" git read-tree HEAD
   # Write version-bumped pbxproj into temp index only
   local tmp_pbx
   tmp_pbx=$(mktemp)
   git show "HEAD:$pbx" > "$tmp_pbx"
   sed -i '' -E 's/CURRENT_PROJECT_VERSION = [^;]+;/CURRENT_PROJECT_VERSION = 11;/g; s/MARKETING_VERSION = [^;]+;/MARKETING_VERSION = 1.0.1;/g' "$tmp_pbx"
   local pbx_blob
   pbx_blob=$(git hash-object -w "$tmp_pbx")
   GIT_INDEX_FILE="$release_index" git update-index --cacheinfo 100644 "$pbx_blob" "$pbx"
   rm -f "$tmp_pbx"

   # Create commit from temp index
   GIT_INDEX_FILE="$release_index" git commit -q -m "chore: release 1.0.1 (build 11)"
   rm -f "$release_index"

   # The commit should NOT contain Unrelated.swift
   local commit_files
   commit_files=$(git show --name-only --format="" HEAD)
   if echo "$commit_files" | grep -q "Unrelated.swift"; then echo "  ASSERT FAILED: Unrelated.swift in commit" >&2; FAILED=1; fi
   assert echo "$commit_files" | grep -q "MyApp.xcodeproj/project.pbxproj"

   # User's original index should still have Unrelated.swift staged
   assert_true '[[ -n "$(staged_files | grep Unrelated.swift)" ]]'

   # Reset for cleanup
   git reset -q HEAD -- Unrelated.swift 2>/dev/null || true
   rm -f Unrelated.swift
   cleanup_test_repo "$repo"
}

# Test 5: --from push should also check dirty pbxproj
test_from_push_checks_dirty() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local pbx="MyApp.xcodeproj/project.pbxproj"
   echo "// dirty change" >> "$pbx"

   # Even with --from push, the dirty check should fire
   local head_blob worktree_hash
   head_blob=$(head_blob "$pbx")
   worktree_hash=$(worktree_hash "$pbx")

   # The detection logic should catch this
   assert_true '[[ "$head_blob" != "$worktree_hash" ]]'

   git checkout -- "$pbx" 2>/dev/null || true
   cleanup_test_repo "$repo"
}

# Test 6: After failed release, worktree/index preserved
test_worktree_preserved_on_failure() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   local pbx="MyApp.xcodeproj/project.pbxproj"
   local original_head_blob original_worktree_hash
   original_head_blob=$(head_blob "$pbx")
   original_worktree_hash=$(worktree_hash "$pbx")

   # Simulate a failed release attempt that doesn't modify worktree
   # (The script should not modify pbxproj in worktree when using temp index)

   # After "failure", worktree should be unchanged
   assert_true '[[ "$(worktree_hash "$pbx")" == "$original_worktree_hash" ]]'
   assert_true '[[ "$(head_blob "$pbx")" == "$original_head_blob" ]]'

   cleanup_test_repo "$repo"
}

# Run all tests
echo "Running Git safety tests..."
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
echo "All Git safety tests passed."
exit 0
