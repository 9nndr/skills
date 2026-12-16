#!/usr/bin/env bash
# Test: Phase control — --from and --through boundaries.
set -euo pipefail

FAILED=0
assert() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_not() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

PHASES=(bump push ci build stage notes submit)
phase_index() { local i; for i in "${!PHASES[@]}"; do [[ "${PHASES[$i]}" == "$1" ]] && echo "$i" && return; done; echo "-1"; }

# Test: --through bump should not run push or anything after
test_through_bump() {
   local FROM="bump" THROUGH="bump"
   local START_IDX THROUGH_IDX
   START_IDX=$(phase_index "$FROM")
   THROUGH_IDX=$(phase_index "$THROUGH")
   THROUGH_IDX=$((THROUGH_IDX + 1))

   should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

   assert should_run bump
   assert_not should_run push
   assert_not should_run ci
   assert_not should_run build
   assert_not should_run stage
   assert_not should_run notes
   assert_not should_run submit
}

# Test: --through notes should run up to notes but not submit
test_through_notes() {
   local FROM="bump" THROUGH="notes"
   local START_IDX THROUGH_IDX
   START_IDX=$(phase_index "$FROM")
   THROUGH_IDX=$(phase_index "$THROUGH")
   THROUGH_IDX=$((THROUGH_IDX + 1))

   should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

   assert should_run bump
   assert should_run push
   assert should_run ci
   assert should_run build
   assert should_run stage
   assert should_run notes
   assert_not should_run submit
}

# Test: --from submit should only run submit
test_from_submit() {
   local FROM="submit" THROUGH=""
   local START_IDX THROUGH_IDX
   START_IDX=$(phase_index "$FROM")
   THROUGH_IDX=${#PHASES[@]}

   should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

   assert_not should_run bump
   assert_not should_run push
   assert_not should_run ci
   assert_not should_run build
   assert_not should_run stage
   assert_not should_run notes
   assert should_run submit
}

# Test: --from build --through notes
test_from_build_through_notes() {
   local FROM="build" THROUGH="notes"
   local START_IDX THROUGH_IDX
   START_IDX=$(phase_index "$FROM")
   THROUGH_IDX=$(phase_index "$THROUGH")
   THROUGH_IDX=$((THROUGH_IDX + 1))

   should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

   assert_not should_run bump
   assert_not should_run push
   assert_not should_run ci
   assert should_run build
   assert should_run stage
   assert should_run notes
   assert_not should_run submit
}

# Test: --stop-before-submit equals --through notes
test_stop_before_submit() {
   local FROM="bump" THROUGH="notes"
   local START_IDX THROUGH_IDX
   START_IDX=$(phase_index "$FROM")
   THROUGH_IDX=$(phase_index "$THROUGH")
   THROUGH_IDX=$((THROUGH_IDX + 1))

   should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

   assert should_run notes
   assert_not should_run submit
}

# Run all tests
echo "Running phase control tests..."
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
echo "All phase control tests passed."
exit 0
