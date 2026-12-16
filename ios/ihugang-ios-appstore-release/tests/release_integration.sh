#!/usr/bin/env bash
# Integration tests: execute the REAL templates/release.sh with mocked asc/gh.
# These tests catch issues that unit tests miss (recursion, pipe/heredoc,
# top-level local, --through control flow, identity fail-closed, etc.)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RELEASE_SH="$REPO_ROOT/templates/release.sh"

# shellcheck source=helpers/git-repo.sh
source "$SCRIPT_DIR/helpers/git-repo.sh"
# shellcheck source=helpers/mock-asc
source "$SCRIPT_DIR/helpers/mock-asc"
# shellcheck source=helpers/mock-gh
source "$SCRIPT_DIR/helpers/mock-gh"

FAILED=0
assert() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_true() { if ! eval "$*"; then echo "  ASSERT FAILED: $*" >&2; FAILED=1; fi; }
assert_false() { if eval "$*"; then echo "  ASSERT FAILED (expected false): $*" >&2; FAILED=1; fi; }

# Setup: create a test repo with release.sh installed and mock binaries
setup_integration_repo() {
   local repo
   repo=$(create_test_repo) || return 1
   cd "$repo"

   # Install release.sh into scripts/
   cp "$RELEASE_SH" scripts/release.sh
   chmod +x scripts/release.sh

   # Create release-notes for version 1.1.0
   mkdir -p release-notes/1.1.0
   printf 'Bug fixes and improvements.\n' > release-notes/1.1.0/en-US.txt

   # Create mock bin directory with asc and gh executables
   mkdir -p .test-bin
   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'
         exit 0
      fi
      exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[]}'
         exit 0
      fi
      exit 0 ;;
   versions)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[]}'
         exit 0
      fi
      exit 0 ;;
   localizations)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"attributes":{"locale":"en-US"}}]}'
         exit 0
      fi
      exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   validate) echo '{"summary":{"errors":0,"blocking":0,"warnings":0,"infos":0},"checks":[]}'; exit 0 ;;
   review)
      if [[ "$2" == "submit" ]]; then
         echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW"}'
         exit 0
      fi
      exit 0 ;;
   submit)
      if [[ "$2" == "status" ]]; then
         echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW","versionString":"1.0.0"}'
         exit 0
      fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
echo "gh $*" >> "${GH_CALL_LOG:-/tmp/gh-calls.log}"
case "$1" in
   auth) exit 0 ;;
   secret)
      if [[ "$2" == "list" ]]; then echo "ASC_API_KEY_P8"; fi
      exit 0 ;;
   variable)
      if [[ "$2" == "list" ]]; then echo "XCODE_VERSION	26.0"; fi
      exit 0 ;;
   run)
      if [[ "$2" == "list" ]]; then echo '[]'; exit 0; fi
      if [[ "$3" == "--json" ]]; then echo '{}'; exit 0; fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   git add -A
   git commit -q -m "add release scripts and notes"

   echo "$repo"
}

# Create a wrapper script that puts .test-bin first in PATH
make_wrapper() {
   local repo="$1"
   local extra_setup="$2"
   cat > "$repo/scripts/run_test.sh" <<WRAPPER
#!/usr/bin/env bash
set -euo pipefail
export PATH="$repo/.test-bin:\$PATH"
export ASC_CALL_LOG="$repo/.asc-calls.log"
export GH_CALL_LOG="$repo/.gh-calls.log"
export GIT_CALL_LOG="$repo/.git-calls.log"
$extra_setup
cd "$repo"
exec bash scripts/release.sh "\$@"
WRAPPER
   chmod +x "$repo/scripts/run_test.sh"
}

# Test 1: --doctor-project should exit 0 and not recurse
test_doctor_no_recursion() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   output=$(bash scripts/run_test.sh --doctor-project 2>&1) || true
   # Should not contain repeated "Usage" lines (recursion symptom)
   local usage_count
   usage_count=$(echo "$output" | grep -c "Usage:" || true)
   assert_true '[[ "$usage_count" -le 1 ]]'

   cleanup_test_repo "$repo"
}

# Test 2: --through bump should NOT query ASC builds
test_through_bump_no_asc_build_query() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Add a mock git that no-ops push — capture real git path to avoid PATH recursion
   mkdir -p .test-bin
   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""
   output=$(bash scripts/run_test.sh 1.1.0 --through bump --yes 2>&1) || true

   # B4 语义：--through bump 不应调用 resolve_build（带 --build-number 的 builds list）
   # 注意：plan 阶段查询 ASC max build（--paginate）是 P0-2 的合法行为
   local resolve_calls=0
   [[ -f "$repo/.asc-calls.log" ]] && \
      resolve_calls=$(grep "builds list" "$repo/.asc-calls.log" | grep -c "build-number" || true)
   assert_true '[[ "$resolve_calls" -eq 0 ]]'

   cleanup_test_repo "$repo"
}

# Test 3: Script does not self-recurse on --check
test_no_self_recursion() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   output=$(timeout 10 bash scripts/run_test.sh --check 2>&1) || true
   local check_count
   check_count=$(echo "$output" | grep -c "环境自检\|Pre-release check" || true)
   assert_true '[[ "$check_count" -le 1 ]]'

   cleanup_test_repo "$repo"
}

# Test 4: ASC build JSON parsing — verify pipe+heredoc fix works
test_asc_build_json_parsing() {
   # Test that the python -c command can parse piped JSON
   local test_json='{"data":[{"attributes":{"version":"42"}}]}'
   local result
   result=$(printf '%s' "$test_json" | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("PARSE_ERROR"); sys.exit(0)
builds=d.get("data",d if isinstance(d,list) else [])
versions=[int(x.get("attributes",{}).get("version","0")) for x in builds if str(x.get("attributes",{}).get("version","")).isdigit()]
print(max(versions) if versions else 0)
' 2>/dev/null || echo "PARSE_ERROR")
   assert '[[ "$result" == "42" ]]'
}

# Test 5: No top-level 'local' keyword (SC2168)
test_no_top_level_local() {
   # Track function scope with awk: local outside any function body is a bug
   local count
   count=$(awk '
      /^[[:space:]]*[A-Za-z_][A-Za-z_0-9]*[[:space:]]*\(\)[[:space:]]*\{/ { in_func=1; next }
      in_func && /^[[:space:]]*\}/ { in_func=0; next }
      /^[[:space:]]*local[[:space:]]/ && !in_func { print }
   ' "$RELEASE_SH" | wc -l | tr -d ' ')
   assert_true '[[ "$count" -eq 0 ]]'
}

# Test 6: --dry-run should exit 0 without side effects
test_dry_run_exits_clean() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   output=$(bash scripts/run_test.sh 1.1.0 --dry-run --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'
   assert 'echo "$output" | grep -qi "dry-run"'

   cleanup_test_repo "$repo"
}

# Test 7: Identity verification is fail-closed (local)
test_identity_fail_closed_local() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Override asc mock to fail on apps list
   cat > .test-bin/asc <<'MOCK_ASC_FAIL'
#!/usr/bin/env bash
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps)
      if [[ "$2" == "list" ]]; then exit 1; fi
      exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then echo '{"data":[]}'; exit 0; fi
      exit 0 ;;
   versions) echo '{"data":[]}'; exit 0 ;;
   localizations) echo '{"data":[{"attributes":{"locale":"en-US"}}]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   validate) echo '{"summary":{"errors":0,"blocking":0,"warnings":0,"infos":0},"checks":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC_FAIL
   chmod +x .test-bin/asc

   make_wrapper "$repo" ""
   # Don't use --dry-run: it exits before preflight/identity check
   output=$(bash scripts/run_test.sh 1.1.0 --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -ne 0 ]]'
   assert 'echo "$output" | grep -qi "fail-closed\|对齐\|alignment"'

   cleanup_test_repo "$repo"
}

# Test 8: Temp index commit leaves clean worktree (actually runs push phase)
test_temp_index_clean_worktree() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Add mock git that no-ops push — capture real git path to avoid PATH recursion
   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
echo "git \$*" >> "\${GIT_CALL_LOG:-/dev/null}"
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""
   # Run through push phase (bump + push), not just bump
   bash scripts/run_test.sh 1.1.0 --through push --yes 2>&1 || true

   # After bump+push, worktree should not show MM status on pbxproj
   local status
   status=$(git status --porcelain 2>/dev/null || true)
   local mm_count
   mm_count=$(echo "$status" | grep -c "^MM" || true)
   assert_true '[[ "$mm_count" -eq 0 ]]'

   # Verify git push was called (proves push phase ran)
   local push_calls=0
   [[ -f "$repo/.git-calls.log" ]] && \
      push_calls=$(grep -c "^git push" "$repo/.git-calls.log" 2>/dev/null || true)
   assert_true '[[ "$push_calls" -ge 1 ]]'

   cleanup_test_repo "$repo"
}

# Test 9: --from submit calls review submit exactly once with correct --build (R3-3)
test_from_submit_review_submit() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Mock asc builds list to return a valid build
   cat > .test-bin/asc <<'MOCK_ASC_BUILD'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'
         exit 0
      fi
      exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then
         # Return a valid build for resolve_build
         if echo "$*" | grep -q "processing-state VALID"; then
            echo '{"data":[{"id":"build-456","attributes":{"version":"2","processingState":"VALID"}}]}'
         else
            echo '{"data":[]}'
         fi
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   versions)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"vid-789","attributes":{"versionString":"1.1.0","platform":"IOS","appStoreState":"PREPARE_FOR_SUBMISSION"}}]}'
         exit 0
      fi
      if [[ "$2" == "create" ]]; then
         echo '{"data":{"id":"vid-789"}}'
         exit 0
      fi
      exit 0 ;;
   localizations)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"attributes":{"locale":"en-US"}}]}'
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   validate) echo '{"summary":{"errors":0,"blocking":0,"warnings":0,"infos":0},"checks":[]}'; exit 0 ;;
   review)
      if [[ "$2" == "submit" ]]; then
         echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW"}'
         exit 0
      fi
      exit 0 ;;
   submit)
      if [[ "$2" == "status" ]]; then
         # First call (before review submit): no existing submission.
         # Second call (after review submit): submit.json exists, return submission info.
         if [[ -f ".release/submit.json" ]]; then
            echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW","versionString":"1.1.0"}'
         else
            echo '{}'
         fi
         exit 0
      fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC_BUILD
   chmod +x .test-bin/asc

   # Mock git that no-ops push — capture real git path to avoid PATH recursion
   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
echo "git \$*" >> "\${GIT_CALL_LOG:-/dev/null}"
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   # Mock gh for CI run
   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
echo "gh $*" >> "${GH_CALL_LOG:-/tmp/gh-calls.log}"
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run)
      if [[ "$2" == "list" ]]; then echo '[]'; exit 0; fi
      if [[ "$2" == "view" ]]; then echo 'completed/success'; exit 0; fi
      if [[ "$2" == "watch" ]]; then exit 0; fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   make_wrapper "$repo" ""

   # R4-1: --from submit requires a valid checkpoint with lastCompletedPhase >= notes
   # R5-2: lastCompletedPhase >= push requires tag to exist
   mkdir -p .release
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   git tag ios-v1.1.0 "$_HEAD_SHA" 2>/dev/null || true
   cat > .release/checkpoint.json <<EOFCP
{"version":"1.1.0","build":"2","tag":"ios-v1.1.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"${_HEAD_SHA}","releaseCommit":"${_HEAD_SHA}","runId":"","notesDigest":"","lastCompletedPhase":"notes"}
EOFCP

   # --from submit: should resolve BUILD_ID, call review submit exactly once, exit 0
   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes 2>&1) && rc=0 || rc=$?

   # Assert: exit code 0
   assert '[[ $rc -eq 0 ]]'

   # Assert: review submit called exactly once
   local submit_calls=0
   [[ -f "$repo/.asc-calls.log" ]] && \
      submit_calls=$(grep -c "review submit" "$repo/.asc-calls.log" || true)
   assert_true '[[ "$submit_calls" -eq 1 ]]'

   # Assert: --build build-456 in the submit call
   local build_match=0
   [[ -f "$repo/.asc-calls.log" ]] && \
      build_match=$(grep "review submit" "$repo/.asc-calls.log" | grep -c "build build-456" || true)
   assert_true '[[ "$build_match" -eq 1 ]]'

   # R8-2: Verify checkpoint after submit has releaseCommit, submissionId, versionId, buildId
   assert '[[ -f .release/checkpoint.json ]]'
   local cp_release_commit cp_sub_id cp_ver_id cp_bld_id tag_sha
   cp_release_commit=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('releaseCommit',''))" 2>/dev/null || echo "")
   cp_sub_id=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('submissionId',''))" 2>/dev/null || echo "")
   cp_ver_id=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('versionId',''))" 2>/dev/null || echo "")
   cp_bld_id=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('buildId',''))" 2>/dev/null || echo "")
   tag_sha=$(git rev-list -n 1 ios-v1.1.0 2>/dev/null || echo "")
   assert '[[ -n "$cp_release_commit" && "$cp_release_commit" == "$tag_sha" ]]'
   assert '[[ -n "$cp_sub_id" ]]'
   assert '[[ -n "$cp_ver_id" ]]'
   assert '[[ -n "$cp_bld_id" ]]'

   cleanup_test_repo "$repo"
}

# Test 9b: Staged pbxproj/RELEASE.md is forbidden before push (R3-2)
test_staged_release_files_forbidden() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Modify pbxproj and stage it
   printf '\n' >> MyApp.xcodeproj/project.pbxproj
   git add MyApp.xcodeproj/project.pbxproj

   make_wrapper "$repo" ""
   # --allow-dirty-pbxproj gets past the dirty check; should die at staged-release-files check
   output=$(bash scripts/run_test.sh 1.1.0 --through push --yes --allow-dirty-pbxproj 2>&1) && rc=0 || rc=$?

   # Assert: script died
   assert '[[ $rc -ne 0 ]]'
   # Assert: error mentions staged release files cannot be safely restored
   assert 'echo "$output" | grep -qi "cannot be safely restored\|无法安全恢复"'

   cleanup_test_repo "$repo"
}

# Test 9c: ALLOW_STALE_LOCALES typo warns about non-existent locale (R3-5)
test_allow_stale_locales_typo_warning() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Mock asc with en-US + zh-Hans locales and a live version (1.0.0)
   cat > .test-bin/asc <<'MOCK_ASC_LOCALE'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'
         exit 0
      fi
      exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then
         if echo "$*" | grep -q "processing-state VALID"; then
            echo '{"data":[{"id":"build-456","attributes":{"version":"2","processingState":"VALID"}}]}'
         else
            echo '{"data":[]}'
         fi
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   versions)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"vid-live","attributes":{"versionString":"1.0.0","platform":"IOS","appStoreState":"READY_FOR_SALE","createdDate":"2024-01-01"}},{"id":"vid-789","attributes":{"versionString":"1.1.0","platform":"IOS","appStoreState":"PREPARE_FOR_SUBMISSION","createdDate":"2024-06-01"}}]}'
         exit 0
      fi
      exit 0 ;;
   localizations)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"attributes":{"locale":"en-US"}},{"attributes":{"locale":"zh-Hans"}}]}'
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   validate) echo '{"summary":{"errors":0,"blocking":0,"warnings":0,"infos":0},"checks":[]}'; exit 0 ;;
   review)
      if [[ "$2" == "submit" ]]; then
         echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW"}'
         exit 0
      fi
      exit 0 ;;
   submit)
      if [[ "$2" == "status" ]]; then
         if [[ -f ".release/submit.json" ]]; then
            echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW","versionString":"1.1.0"}'
         else
            echo '{}'
         fi
         exit 0
      fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC_LOCALE
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
echo "gh $*" >> "${GH_CALL_LOG:-/tmp/gh-calls.log}"
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run)
      if [[ "$2" == "list" ]]; then echo '[]'; exit 0; fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   make_wrapper "$repo" ""

   # R4-1: --from submit requires a valid checkpoint
   # R5-2: lastCompletedPhase >= push requires tag to exist
   mkdir -p .release
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   git tag ios-v1.1.0 "$_HEAD_SHA" 2>/dev/null || true
   cat > .release/checkpoint.json <<EOFCP
{"version":"1.1.0","build":"2","tag":"ios-v1.1.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"${_HEAD_SHA}","releaseCommit":"${_HEAD_SHA}","runId":"","notesDigest":"","lastCompletedPhase":"notes"}
EOFCP

   # --from submit with a typo: zh-Hanss instead of zh-Hans
   # Should warn about typo, then die because zh-Hans is missing from LOCALES
   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes --allow-stale-release-notes zh-Hanss 2>&1) || true

   # Assert: typo warning is in output
   assert 'echo "$output" | grep -q "zh-Hanss"'
   assert 'echo "$output" | grep -qi "does not exist\|不存在"'

   cleanup_test_repo "$repo"
}

# Test 10: --doctor-project is read-only (no .release/ created)
test_doctor_readonly() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Ensure .release/ does not exist before
   [[ -d .release ]] && rm -rf .release

   make_wrapper "$repo" ""
   bash scripts/run_test.sh --doctor-project 2>&1 || true

   # .release/ should NOT have been created
   assert_false '[[ -d .release ]]'

   cleanup_test_repo "$repo"
}

# Test 11: submit status query failure is fail-closed (F2)
test_submit_status_query_fail_closed() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Mock asc: builds resolve OK, version exists, but submit status query FAILS
   cat > .test-bin/asc <<'MOCK_ASC_SUBFAIL'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/dev/null}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'
         exit 0
      fi
      exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then
         if echo "$*" | grep -q "processing-state VALID"; then
            echo '{"data":[{"id":"build-456","attributes":{"version":"2","processingState":"VALID"}}]}'
         else
            echo '{"data":[]}'
         fi
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   versions)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"vid-789","attributes":{"versionString":"1.1.0","platform":"IOS","appStoreState":"PREPARE_FOR_SUBMISSION"}}]}'
         exit 0
      fi
      exit 0 ;;
   localizations)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"attributes":{"locale":"en-US"}}]}'
         exit 0
      fi
      if [[ "$2" == "update" ]]; then exit 0; fi
      exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   validate) echo '{"summary":{"errors":0,"blocking":0,"warnings":0,"infos":0},"checks":[]}'; exit 0 ;;
   review)
      if [[ "$2" == "submit" ]]; then
         echo '{"id":"sub-123","state":"WAITING_FOR_REVIEW"}'
         exit 0
      fi
      exit 0 ;;
   submit)
      if [[ "$2" == "status" ]]; then exit 1; fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC_SUBFAIL
   chmod +x .test-bin/asc

   make_wrapper "$repo" ""

   # R4-1: --from submit requires a valid checkpoint
   # R5-2: lastCompletedPhase >= push requires tag to exist
   mkdir -p .release
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   git tag ios-v1.1.0 "$_HEAD_SHA" 2>/dev/null || true
   cat > .release/checkpoint.json <<EOFCP
{"version":"1.1.0","build":"2","tag":"ios-v1.1.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"${_HEAD_SHA}","releaseCommit":"${_HEAD_SHA}","runId":"","notesDigest":"","lastCompletedPhase":"notes"}
EOFCP

   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes 2>&1) && rc=0 || rc=$?

   # Must fail (fail-closed), and must NOT have called review submit
   assert '[[ $rc -ne 0 ]]'
   assert 'echo "$output" | grep -qi "fail-closed\|无法确认"'
   local submit_calls=0
   [[ -f "$repo/.asc-calls.log" ]] && \
      submit_calls=$(grep -c "review submit" "$repo/.asc-calls.log" || true)
   assert_true '[[ "$submit_calls" -eq 0 ]]'

   cleanup_test_repo "$repo"
}

# Test 11: --from without checkpoint must die (R4-1)
test_from_without_checkpoint_dies() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   # No checkpoint created — --from submit must die
   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -ne 0 ]]'
   assert 'echo "$output" | grep -qi "requires a valid checkpoint\|需要有效 checkpoint"'

   cleanup_test_repo "$repo"
}

# Test 12: Checkpoint missing commit field must die (R5-2)
test_checkpoint_missing_commit_dies() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   mkdir -p .release
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   git tag ios-v1.1.0 "$_HEAD_SHA" 2>/dev/null || true
   # Checkpoint without commit field
   cat > .release/checkpoint.json <<'EOFCP'
{"version":"1.1.0","build":"2","tag":"ios-v1.1.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"","releaseCommit":"","runId":"","notesDigest":"","lastCompletedPhase":"notes"}
EOFCP

   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -ne 0 ]]'
   assert 'echo "$output" | grep -qi "missing commit\|缺少 commit"'

   cleanup_test_repo "$repo"
}

# Test 13: lastCompletedPhase too early must die (R4-1)
test_checkpoint_phase_too_early_dies() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   make_wrapper "$repo" ""
   mkdir -p .release
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   # lastCompletedPhase=bump, but --from submit requires >= notes
   cat > .release/checkpoint.json <<EOFCP
{"version":"1.1.0","build":"2","tag":"ios-v1.1.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"${_HEAD_SHA}","runId":"","notesDigest":"","lastCompletedPhase":"bump"}
EOFCP

   output=$(bash scripts/run_test.sh 1.1.0 --from submit --yes 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -ne 0 ]]'
   assert 'echo "$output" | grep -qi "has not completed\|尚未完成"'

   cleanup_test_repo "$repo"
}

# Test 14: --through bump then --from push works (R4-3)
test_through_bump_then_from_push() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Mock asc and gh minimally
   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
echo "gh $*" >> "${GH_CALL_LOG:-/tmp/gh-calls.log}"
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run) [[ "$2" == "list" ]] && echo '[]'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
echo "git \$*" >> "\${GIT_CALL_LOG:-/dev/null}"
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""

   # Phase 1: --through bump
   output=$(bash scripts/run_test.sh 1.1.0 --through bump --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'
   # Checkpoint should exist with lastCompletedPhase=bump
   assert '[[ -f .release/checkpoint.json ]]'
   assert 'grep -q "\"lastCompletedPhase\": \"bump\"" .release/checkpoint.json'

   # Phase 2: --from push (should not die on dirty pbxproj — R4-3)
   output=$(bash scripts/run_test.sh 1.1.0 --from push --through push --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'
   # Should not complain about pbxproj being dirty
   assert '! echo "$output" | grep -qi "uncommitted changes unrelated"'

   cleanup_test_repo "$repo"
}

# Test 15: Unstaged RELEASE.md content does not enter release commit (R5-1)
test_unstaged_release_md_not_committed() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Add a line to RELEASE.md that should NOT appear in the release commit
   printf '\n## SECRET USER CONTENT\nThis should not be committed.\n' >> RELEASE.md

   # Mock asc and gh
   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run) [[ "$2" == "list" ]] && echo '[]'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""

   # --through push with --allow-dirty-pbxproj (RELEASE.md is dirty)
   output=$(bash scripts/run_test.sh 1.1.0 --through push --yes --allow-dirty-pbxproj 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -eq 0 ]]'
   # The release commit should NOT contain the secret user content
   local last_commit_msg
   last_commit_msg=$($REAL_GIT log -1 --format='%s' HEAD 2>/dev/null || echo "")
   local committed_release_md
   committed_release_md=$($REAL_GIT show HEAD:RELEASE.md 2>/dev/null || echo "")
   assert '! echo "$committed_release_md" | grep -q "SECRET USER CONTENT"'

   cleanup_test_repo "$repo"
}

# Test 16: Tracked RELEASE.md with unstaged user mods — user content not in commit, preserved in worktree (R5-1)
test_tracked_release_md_dirty_not_committed() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Commit a standard RELEASE.md first so it's tracked in HEAD
   cat > RELEASE.md <<'RELMD'
# Release Notes

| Marketing (`MARKETING_VERSION`) | **1.0.0** |
| Build (`CURRENT_PROJECT_VERSION`) | **1** |
RELMD
   git add RELEASE.md
   git commit -q -m "add RELEASE.md"

   # Now append user content (unstaged modification to tracked file)
   printf '\n## SECRET USER CONTENT\nThis should not be committed.\n' >> RELEASE.md

   # Mock asc and gh
   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
echo "asc $*" >> "${ASC_CALL_LOG:-/tmp/asc-calls.log}"
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run) [[ "$2" == "list" ]] && echo '[]'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""

   # --through push with --allow-dirty-pbxproj (RELEASE.md is dirty with user content)
   output=$(bash scripts/run_test.sh 1.1.0 --through push --yes --allow-dirty-pbxproj 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -eq 0 ]]'

   # The release commit should NOT contain the secret user content
   local committed_release_md
   committed_release_md=$($REAL_GIT show HEAD:RELEASE.md 2>/dev/null || echo "")
   assert '! echo "$committed_release_md" | grep -q "SECRET USER CONTENT"'

   # The release commit should contain the bumped version numbers
   assert 'echo "$committed_release_md" | grep -q "1.1.0"'
   assert 'echo "$committed_release_md" | grep -F -q "**2**"'

   # User content should still be in worktree
   assert 'grep -q "SECRET USER CONTENT" RELEASE.md'

   # git diff should only show the user's original modification (not version bump)
   local diff_output
   diff_output=$($REAL_GIT diff -- RELEASE.md 2>/dev/null || echo "")
   assert 'echo "$diff_output" | grep -q "SECRET USER CONTENT"'
   # Diff should not contain old version 1.0.0 (both HEAD and worktree have 1.1.0)
   assert '! echo "$diff_output" | grep -F -q "1.0.0"'

   cleanup_test_repo "$repo"
}

# Test 17: push checkpoint releaseCommit equals tag commit (R7-2)
test_push_checkpoint_release_commit_equals_tag() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run) [[ "$2" == "list" ]] && echo '[]'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""

   output=$(bash scripts/run_test.sh 1.1.0 --through push --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'

   # checkpoint should have releaseCommit
   assert 'grep -q "releaseCommit" .release/checkpoint.json'

   # releaseCommit should equal tag commit
   local cp_release_commit tag_sha
   cp_release_commit=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('releaseCommit',''))" 2>/dev/null || echo "")
   tag_sha=$($REAL_GIT rev-list -n 1 ios-v1.1.0 2>/dev/null || echo "")
   assert '[[ -n "$cp_release_commit" && "$cp_release_commit" == "$tag_sha" ]]'

   cleanup_test_repo "$repo"
}

# Test 18: HEAD advances but releaseCommit stays as tag commit (R7-1)
test_head_advances_release_commit_preserved() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   cat > .test-bin/gh <<'MOCK_GH'
#!/usr/bin/env bash
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run) [[ "$2" == "list" ]] && echo '[]'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH
   chmod +x .test-bin/gh

   REAL_GIT=$(command -v git)
   cat > .test-bin/git <<MOCK_GIT
#!/usr/bin/env bash
if [[ "\$1" == "push" ]]; then exit 0; fi
exec "$REAL_GIT" "\$@"
MOCK_GIT
   chmod +x .test-bin/git

   make_wrapper "$repo" ""

   # Phase 1: --through push
   output=$(bash scripts/run_test.sh 1.1.0 --through push --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'

   local tag_sha
   tag_sha=$($REAL_GIT rev-list -n 1 ios-v1.1.0 2>/dev/null || echo "")

   # Add a regular commit after the release commit
   echo "new file" > extra.txt
   $REAL_GIT add extra.txt
   $REAL_GIT commit -q -m "regular commit after release"

   # Phase 2: --from ci (should pass checkpoint validation despite HEAD != tag)
   # Mock gh to return a completed run matching tag sha
   cat > .test-bin/gh <<'MOCK_GH2'
#!/usr/bin/env bash
case "$1" in
   auth) exit 0 ;;
   secret) [[ "$2" == "list" ]] && echo "ASC_API_KEY_P8"; exit 0 ;;
   variable) [[ "$2" == "list" ]] && echo "XCODE_VERSION	26.0"; exit 0 ;;
   run)
      if [[ "$2" == "list" ]]; then
         echo "[{\"databaseId\":12345,\"headSha\":\"MOCK_SHA\",\"status\":\"completed\",\"conclusion\":\"success\"}]"
      elif [[ "$2" == "view" ]]; then
         echo "{\"status\":\"completed\",\"conclusion\":\"success\"}"
      fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_GH2
   chmod +x .test-bin/gh

   # Mock asc to return a build for the version
   cat > .test-bin/asc <<'MOCK_ASC2'
#!/usr/bin/env bash
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   builds)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"build123","attributes":{"version":"1.1.0","uploadedDate":"2025-01-01","processingState":"VALID"}}]}'
      fi
      exit 0 ;;
   versions) [[ "$2" == "list" ]] && echo '{"data":[]}'; exit 0 ;;
   certificates) echo '{"data":[]}'; exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC2
   chmod +x .test-bin/asc

   output=$(bash scripts/run_test.sh 1.1.0 --from ci --through ci --yes 2>&1) && rc=0 || rc=$?
   assert '[[ $rc -eq 0 ]]'

   # releaseCommit should still equal tag commit, not current HEAD
   local cp_release_commit head_sha
   cp_release_commit=$(python3 -c "import json;print(json.load(open('.release/checkpoint.json')).get('releaseCommit',''))" 2>/dev/null || echo "")
   head_sha=$($REAL_GIT rev-parse HEAD 2>/dev/null || echo "")
   assert '[[ -n "$cp_release_commit" && "$cp_release_commit" == "$tag_sha" ]]'
   assert '[[ "$head_sha" != "$tag_sha" ]]'

   cleanup_test_repo "$repo"
}

# Test 19: --reconcile VERSION ignores old checkpoint and submit.json, queries specified version (R6-2)
test_reconcile_version_ignores_stale_state() {
   local repo
   repo=$(setup_integration_repo) || return 1
   cd "$repo"

   # Create a stale checkpoint for version 1.0.0
   mkdir -p .release
   cat > .release/checkpoint.json <<'EOFCP'
{"version":"1.0.0","build":"1","tag":"ios-v1.0.0","appId":"1234567890","bundleId":"com.example.MyApp","commit":"abc123","releaseCommit":"abc123","submissionId":"old-sid-100","versionId":"old-vid-100","buildId":"old-bid-100","lastCompletedPhase":"submit"}
EOFCP

   # Create a stale submit.json
   echo '{"id":"old-sid-100","state":"WAITING_FOR_REVIEW"}' > .release/submit.json

   # Mock asc: submit status for old-sid should NOT be called; versions list should return 1.2.0
   cat > .test-bin/asc <<'MOCK_ASC'
#!/usr/bin/env bash
echo "asc $*" >> .asc-calls.log
case "$1" in
   --version) echo "0.5.0"; exit 0 ;;
   auth) exit 0 ;;
   apps) [[ "$2" == "list" ]] && echo '{"data":[{"id":"1234567890","attributes":{"name":"MyApp","bundleId":"com.example.MyApp"}}]}'; exit 0 ;;
   versions)
      if [[ "$2" == "list" ]]; then
         echo '{"data":[{"id":"vid-120","attributes":{"versionString":"1.2.0","appStoreState":"PREPARE_FOR_SUBMISSION"}}]}'
      fi
      exit 0 ;;
   submit)
      if [[ "$2" == "status" && "$3" == "--version-id" ]]; then
         # Querying by version-id for 1.2.0
         echo '{"id":"new-sid-120","state":"WAITING_FOR_REVIEW","versionString":"1.2.0"}'
      fi
      exit 0 ;;
   *) exit 0 ;;
esac
MOCK_ASC
   chmod +x .test-bin/asc

   make_wrapper "$repo" ""

   # --reconcile 1.2.0 should ignore old checkpoint (1.0.0) and old submit.json
   output=$(bash scripts/run_test.sh --reconcile 1.2.0 2>&1) && rc=0 || rc=$?

   assert '[[ $rc -eq 0 ]]'
   # Should query ASC for version 1.2.0, not use old submissionId
   assert 'grep -q "1.2.0" .asc-calls.log || echo "$output" | grep -q "1.2.0"'
   # Should NOT query old-sid-100
   assert '! grep -q "old-sid-100" .asc-calls.log'

   cleanup_test_repo "$repo"
}

# Run all tests
echo "Running integration tests (real release.sh with mocks)..."

for test_func in $(declare -F | grep ' -f test_' | awk '{print $3}'); do
   echo -n "  ${test_func} ... "
   FAILED=0
   if "$test_func" 2>&1; then
      [[ $FAILED -eq 0 ]] && echo "PASS" || echo "FAIL"
   else
      echo "FAIL"
      FAILED=1
   fi
   [[ $FAILED -ne 0 ]] && exit 1
done

echo "All integration tests passed."
exit 0
