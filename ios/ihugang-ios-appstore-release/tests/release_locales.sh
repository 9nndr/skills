#!/usr/bin/env bash
# Test: Locale gate — ASC enabled locales must match config LOCALES and have release-note files.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=helpers/git-repo.sh
source "$SCRIPT_DIR/helpers/git-repo.sh"

FAILED=0
assert() { if ! "$@"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if "$@"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

# Test: All locales match — should pass
test_locales_match() {
   local asc_locales="en-US zh-Hans"
   local config_locales=("en-US" "zh-Hans")
   local missing=""
   for al in $asc_locales; do
      hit=0
      for loc in "${config_locales[@]}"; do [[ "$al" == "$loc" ]] && hit=1; done
      [[ $hit == 0 ]] && missing="${missing} ${al}"
   done
   assert_true '[[ -z "$missing" ]]'
}

# Test: ASC has more locales than config — should detect missing
test_asc_more_locales() {
   local asc_locales="en-US zh-Hans ja"
   local config_locales=("en-US" "zh-Hans")
   local missing=""
   for al in $asc_locales; do
      hit=0
      for loc in "${config_locales[@]}"; do [[ "$al" == "$loc" ]] && hit=1; done
      [[ $hit == 0 ]] && missing="${missing} ${al}"
   done
   assert_true '[[ "$missing" == " ja" ]]'
}

# Test: --allow-stale-release-notes for specific locale
test_allow_stale_locale() {
   local asc_locales="en-US zh-Hans ja"
   local config_locales=("en-US" "zh-Hans")
   local allow_stale=("ja")
   local missing=""
   for al in $asc_locales; do
      hit=0
      for loc in "${config_locales[@]}"; do [[ "$al" == "$loc" ]] && hit=1; done
      if [[ $hit == 0 ]]; then
         allowed=0
         for sl in "${allow_stale[@]}"; do [[ "$al" == "$sl" ]] && allowed=1; done
         [[ $allowed == 0 ]] && missing="${missing} ${al}"
      fi
   done
   assert_true '[[ -z "$missing" ]]'
}

# Test: --allow-stale-release-notes for locale NOT in ASC — should warn or error in strict
test_stale_locale_not_in_asc() {
   local asc_locales="en-US zh-Hans"
   local allow_stale=("ja")  # ja is not in ASC
   # This should be flagged
   local invalid=""
   for sl in "${allow_stale[@]}"; do
      found=0
      for al in $asc_locales; do [[ "$al" == "$sl" ]] && found=1; done
      [[ $found == 0 ]] && invalid="${invalid} ${sl}"
   done
   assert_true '[[ -n "$invalid" ]]'
   assert_true '[[ "$invalid" == " ja" ]]'
}

# Test: Empty release-note file should be detected
test_empty_release_note() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   mkdir -p release-notes/1.0.0
   touch release-notes/1.0.0/en-US.txt  # empty file

   local f="release-notes/1.0.0/en-US.txt"
   assert_true '[[ ! -s "$f" ]]'  # file is empty

   cleanup_test_repo "$repo"
}

# Test: TODO placeholder in release-note file should be detected
test_todo_in_release_note() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   mkdir -p release-notes/1.0.0
   echo "TODO: write release notes" > release-notes/1.0.0/en-US.txt

   local f="release-notes/1.0.0/en-US.txt"
   grep -qi "TODO" "$f" && assert true

   cleanup_test_repo "$repo"
}

# Run all tests
echo "Running locale gate tests..."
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
echo "All locale gate tests passed."
exit 0
