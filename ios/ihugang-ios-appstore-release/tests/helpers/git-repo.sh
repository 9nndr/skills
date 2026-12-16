#!/usr/bin/env bash
# Test helper: create a temporary Git repository with a minimal iOS project structure.
# Source this file from test files; do not execute directly.

# Creates a temp git repo and echoes its path. Sets up:
#   - .gitignore with .release/
#   - minimal project.pbxproj with MARKETING_VERSION / CURRENT_PROJECT_VERSION
#   - scripts/release.config.sh with test values
#   - .github/workflows/ios-release.yml (minimal stub)
#   - release-notes/ directory
#   - git init, initial commit on main branch
create_test_repo() {
   local repo
   repo=$(mktemp -d)
   cd "$repo" || return 1

   git init -q
   git config user.email "test@example.com"
   git config user.name "Test User"
   git config commit.gpgsign false

   # .gitignore
   printf '.release/\n.asc/release/\n' > .gitignore

   # Minimal pbxproj
   mkdir -p MyApp.xcodeproj
   cat > MyApp.xcodeproj/project.pbxproj <<'PBX'
// !$*UTF8*$!
{
    archiveVersion = 1;
    objectVersion = 56;
    objects = {
        /* Begin XCBuildConfiguration section */
        19C28FDF1117E1A8000D715A /* Debug */ = {
            isa = XCBuildConfiguration;
            buildSettings = {
                PRODUCT_BUNDLE_IDENTIFIER = "com.example.MyApp";
                MARKETING_VERSION = "1.0.0";
                CURRENT_PROJECT_VERSION = 1;
            };
            name = Debug;
        };
        19C28FE01117E1A8000D715A /* Release */ = {
            isa = XCBuildConfiguration;
            buildSettings = {
                PRODUCT_BUNDLE_IDENTIFIER = "com.example.MyApp";
                MARKETING_VERSION = "1.0.0";
                CURRENT_PROJECT_VERSION = 1;
            };
            name = Release;
        };
        /* End XCBuildConfiguration section */
    };
    rootObject = 29B97313FDCFA39411CA2CEA /* Project object */;
}
PBX

   # Config
   mkdir -p scripts release-notes .github/workflows
   cat > scripts/release.config.sh <<'CFG'
APP_ID="1234567890"
PBXPROJ="MyApp.xcodeproj/project.pbxproj"
LOCALES=(en-US)
PLATFORM="IOS"
TAG_PREFIX="ios-v"
WORKFLOW_FILE="ios-release.yml"
MAIN_BRANCH="main"
BUNDLE_ID="com.example.MyApp"
CFG

   # Minimal workflow stub
   cat > .github/workflows/ios-release.yml <<'YML'
name: iOS Release
on:
  push:
    tags:
      - 'ios-v*'
jobs:
  build-upload:
    runs-on: macos-26
    steps:
      - uses: actions/checkout@v5
      - name: Build
        run: echo "build stub"
YML

   # Initial commit
   git add -A
   git commit -q -m "initial commit"

   # Return to original dir; echo repo path for caller
   echo "$repo"
}

# Clean up a test repo directory
cleanup_test_repo() {
   [[ -n "$1" && -d "$1" ]] && rm -rf "$1"
}

# Get the HEAD blob hash of a file in the repo
head_blob() {
   local file="$1"
   git rev-parse --quiet "HEAD:${file}" 2>/dev/null || echo ""
}

# Get the worktree hash of a file
worktree_hash() {
   local file="$1"
   git hash-object "$file" 2>/dev/null || echo ""
}

# Get the index blob hash of a file
index_blob() {
   local file="$1"
   git ls-files -s -- "$file" 2>/dev/null | awk '{print $2}' || echo ""
}

# Get list of staged files (names only)
staged_files() {
   git diff --cached --name-only 2>/dev/null || echo ""
}

# Check if worktree is clean (no unstaged or staged changes)
worktree_clean() {
   [[ -z "$(git status --porcelain 2>/dev/null)" ]]
}
