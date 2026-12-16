#!/usr/bin/env bash
# smoke-test.sh — generates representative projects and verifies that each one
# formats, vets, builds and passes unit tests. Run it after changing assets or versions.
#
# Usage: scripts/smoke-test.sh [--docker] [--lint] [--keep] [--only <case>]
#   --docker        also run `docker build` for every case (slow; needs a Docker daemon)
#   --lint          also run golangci-lint and gosec locally when installed
#   --keep          keep generated projects (printed at the end) instead of deleting them
#   --only <case>   run a single case by name (see CASES below)
#
# Environment:
#   FORBIDDEN_PATTERNS  extended regex; the test fails if it matches anywhere in the skill
#                       directory or in generated projects (use it to keep private names out)
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=versions.env
source "$SKILL_DIR/scripts/versions.env"
DOCKER=0 LINT=0 KEEP=0 ONLY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --docker) DOCKER=1; shift ;;
    --lint)   LINT=1; shift ;;
    --keep)   KEEP=1; shift ;;
    --only)   ONLY="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

# name | profile | modules | extra bootstrap args
CASES=(
  "service-full|service|db,cache,http,grpc,kafka|"
  "service-http|service|http|"
  "service-grpc-db|service|db,grpc|"
  "worker-kafka|worker|db,kafka|"
  "worker-ticker|worker|cache|"
  "cli-bare|cli||"
  "cli-db-private|cli|db|--private git.example.com/org/*"
)

WORK="$(mktemp -d "${TMPDIR:-/tmp}/go-forge-smoke.XXXXXX")"
[ "$KEEP" -eq 1 ] || trap 'rm -rf "$WORK"' EXIT
fail=0
step() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

# ---------- static checks on the skill itself ----------
step "skill: SKILL.md frontmatter and placeholders"
head -1 "$SKILL_DIR/SKILL.md" | grep -q '^---$' || { echo "SKILL.md must start with frontmatter"; fail=1; }
name="$(sed -n 's/^name: *//p' "$SKILL_DIR/SKILL.md" | head -1)"
[ "$name" = "$(basename "$SKILL_DIR")" ] || { echo "SKILL.md name '$name' must equal directory name '$(basename "$SKILL_DIR")'"; fail=1; }
[ "$(wc -l < "$SKILL_DIR/SKILL.md")" -le 500 ] || { echo "SKILL.md exceeds 500 lines"; fail=1; }
if [ -n "${FORBIDDEN_PATTERNS:-}" ] && grep -rnE "$FORBIDDEN_PATTERNS" "$SKILL_DIR" --exclude-dir=.git; then
  echo "forbidden pattern found in skill directory"; fail=1
fi

# ---------- generated projects ----------
for c in "${CASES[@]}"; do
  IFS='|' read -r cname profile modules extra <<<"$c"
  [ -z "$ONLY" ] || [ "$ONLY" = "$cname" ] || continue
  dest="$WORK/$cname"
  step "case $cname: profile=$profile modules=${modules:-none} $extra"

  # shellcheck disable=SC2086
  if ! "$SKILL_DIR/scripts/bootstrap.sh" --module "example.com/acme/$cname" --profile "$profile" \
        --modules "${modules:-none}" --dest "$dest" $extra; then
    echo "FAIL $cname: bootstrap"; fail=1; continue
  fi

  if [ -n "${FORBIDDEN_PATTERNS:-}" ] && grep -rnE "$FORBIDDEN_PATTERNS" "$dest"; then
    echo "FAIL $cname: forbidden pattern in generated project"; fail=1
  fi
  if grep -rnE '\{\{[#/A-Za-z]' "$dest" --exclude-dir=.git; then
    echo "FAIL $cname: unrendered template directive"; fail=1
  fi
  if [ "$modules" != "${modules/db/}" ]; then
    ls "$dest"/migrations/*_init.sql >/dev/null 2>&1 || { echo "FAIL $cname: migrations missing"; fail=1; }
    grep -q '^COPY migrations' "$dest/Dockerfile" || { echo "FAIL $cname: Dockerfile lacks COPY migrations"; fail=1; }
  else
    [ ! -d "$dest/migrations" ] || { echo "FAIL $cname: migrations/ must not exist without db"; fail=1; }
    ! grep -q '^COPY migrations' "$dest/Dockerfile" || { echo "FAIL $cname: Dockerfile copies migrations without db"; fail=1; }
  fi

  # Run the checks in a subshell that is NOT part of an `||`/`if` list: bash ignores `set -e`
  # inside such lists, which would make every check but the last one non-fatal.
  set +e
  (
    set -e
    cd "$dest"
    unfmt="$(gofmt -l .)"; [ -z "$unfmt" ] || { echo "gofmt needed: $unfmt"; exit 1; }
    go vet ./...
    go build -o /dev/null .
    go test -short -race ./... 2>&1 | grep -vE '^(ok|\?)' || true
    go test -short ./... >/dev/null
    go run . version | grep -q "$cname dev"
    if [ "$modules" != "${modules/grpc/}" ] && command -v protoc >/dev/null; then
      # grpc: a minimal proto must generate, compile and pass the gosec exclusion for api/gen.
      mkdir -p api/proto/ping/v1
      cat > api/proto/ping/v1/ping.proto <<'PROTO'
syntax = "proto3";
package ping.v1;
option go_package = "MODULE_PLACEHOLDER/api/gen/ping/v1;pingv1";
service Ping { rpc Ping(PingRequest) returns (PingResponse); }
message PingRequest {}
message PingResponse { string message = 1; }
PROTO
      sed -i.bak "s|MODULE_PLACEHOLDER|example.com/acme/$cname|" api/proto/ping/v1/ping.proto && rm -f api/proto/ping/v1/ping.proto.bak
      make proto >/dev/null
      test -f api/gen/ping/v1/ping_grpc.pb.go
      go build ./... && go vet ./...
    fi
    if [ "$LINT" -eq 1 ]; then
      # Same pinned gosec the Dockerfile runs; local gosec/golangci-lint binaries may lag behind the Go version.
      make secure >/dev/null
      if command -v golangci-lint >/dev/null && golangci-lint version >/dev/null 2>&1; then
        golangci-lint run ./... || echo "warning: golangci-lint failed (often an old binary vs. go directive); not fatal"
      fi
    fi
    if [ "$DOCKER" -eq 1 ]; then
      if [ "$extra" != "${extra/--private/}" ]; then
        : > "$WORK/netrc"; DOCKER_BUILDKIT=1 docker build --secret id=netrc,src="$WORK/netrc" -t "go-forge-smoke/$cname" . >/dev/null
      else
        DOCKER_BUILDKIT=1 docker build -t "go-forge-smoke/$cname" . >/dev/null
      fi
      docker run --rm "go-forge-smoke/$cname" version | grep -q "$cname"
      docker image rm -f "go-forge-smoke/$cname" >/dev/null
    fi
  )
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || { echo "FAIL $cname"; fail=1; continue; }
  echo "OK   $cname"
done

if [ "$fail" -ne 0 ]; then echo; echo "SMOKE TEST FAILED"; exit 1; fi
echo; echo "SMOKE TEST PASSED"
[ "$KEEP" -eq 1 ] && echo "generated projects kept in $WORK"
exit 0
