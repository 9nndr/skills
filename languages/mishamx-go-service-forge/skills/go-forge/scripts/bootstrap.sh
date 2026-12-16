#!/usr/bin/env bash
# bootstrap.sh — generates a Go service skeleton from go-forge assets.
#
# Usage:
#   bootstrap.sh --module <go module path> --profile <service|worker|cli> \
#     [--modules db,cache,http,grpc,kafka] [--prefix PFX] [--binary name] \
#     [--private 'git.example.com/org/*'] [--dest dir] [--force] [--no-tidy]
#
# Profiles (what the binary does):
#   service  long-running server: `serve` command (+ `migrate` with db, + `worker` with kafka)
#            default modules: db,http. Requires http and/or grpc.
#   worker   background processor: `worker` command (+ `migrate` with db)
#            default modules: db. Allowed modules: db, cache, kafka.
#   cli      command-line tool: only `version` + your own subcommands
#            default modules: none. Allowed modules: db, cache.
#
# Modules (what the binary can talk to):
#   db     PostgreSQL via pgx + sql-migrate migrations (adds migrations/ and `migrate` command)
#   cache  key/value cache with in-memory and Redis drivers
#   http   HTTP server (net/http) with /healthz, /readyz, /metrics
#   grpc   gRPC server with health and reflection
#   kafka  Kafka consumer (segmentio/kafka-go) driving the `worker` command
#
# Pinned library versions live in versions.env (override via environment).
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ASSETS="$SKILL_DIR/assets"
# shellcheck source=versions.env
source "$SKILL_DIR/scripts/versions.env"

MODULE="" BINARY="" PREFIX="" PROFILE="" MODULES="" PRIVATE_MODULES="" DEST="." FORCE=0 TIDY=1 MODULES_SET=0

usage() { sed -n '2,25p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
die() { echo "bootstrap: $*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --module)  MODULE="$2"; shift 2 ;;
    --binary)  BINARY="$2"; shift 2 ;;
    --prefix)  PREFIX="$2"; shift 2 ;;
    --profile) PROFILE="$2"; shift 2 ;;
    --modules) MODULES="$2"; MODULES_SET=1; shift 2 ;;
    --private) PRIVATE_MODULES="$2"; shift 2 ;;
    --dest)    DEST="$2"; shift 2 ;;
    --force)   FORCE=1; shift ;;
    --no-tidy) TIDY=0; shift ;;
    -h|--help) usage 0 ;;
    *) die "unknown argument: $1 (see --help)" ;;
  esac
done

# ---------- derive and validate parameters ----------
[ -n "$MODULE" ]  || die "--module is required (e.g. github.com/org/billing)"
[[ "$MODULE" =~ ^[A-Za-z0-9._~-]+(/[A-Za-z0-9._~-]+)+$ ]] || die "--module must look like host/org/name, got '$MODULE'"
[ -n "$PROFILE" ] || die "--profile is required: service | worker | cli"
case "$PROFILE" in service|worker|cli) ;; *) die "unknown profile '$PROFILE'" ;; esac

[ -n "$BINARY" ] || BINARY="$(basename "$MODULE")"
[[ "$BINARY" =~ ^[a-z0-9][a-z0-9_-]*$ ]] || die "--binary must be lowercase [a-z0-9_-], got '$BINARY'"

# Prefix: first two letters of each word for multi-word names (billing-gateway → BIGA),
# consonants only, max 4, for single words (courses → CRS, searcher → SRCH).
derive_prefix() {
  local name="$1" words w out=""
  IFS='-_' read -r -a words <<<"$name"
  if [ "${#words[@]}" -gt 1 ]; then
    for w in "${words[@]}"; do out+="${w:0:2}"; done
  else
    out="$(printf '%s' "$name" | tr -d 'aeiou' )"
  fi
  out="$(printf '%s' "$out" | tr '[:lower:]' '[:upper:]' | tr -cd 'A-Z0-9')"
  printf '%s' "${out:0:4}"
}
[ -n "$PREFIX" ] || PREFIX="$(derive_prefix "$BINARY")"
[[ "$PREFIX" =~ ^[A-Z][A-Z0-9]{1,7}$ ]] || die "--prefix must be 2-8 uppercase letters/digits, got '$PREFIX'"

if [ "$MODULES_SET" -eq 0 ]; then
  case "$PROFILE" in service) MODULES="db,http" ;; worker) MODULES="db" ;; cli) MODULES="" ;; esac
fi
[ "$MODULES" = "none" ] && MODULES=""
IFS=',' read -r -a MODS <<<"$MODULES"
has() { local m; for m in "${MODS[@]:-}"; do [ "$m" = "$1" ] && return 0; done; return 1; }
for m in "${MODS[@]:-}"; do
  [ -z "$m" ] && continue
  case "$m" in db|cache|http|grpc|kafka) ;; *) die "unknown module '$m' (known: db,cache,http,grpc,kafka)" ;; esac
done
case "$PROFILE" in
  service) has http || has grpc || die "profile 'service' needs module http and/or grpc" ;;
  worker)  (has http || has grpc) && die "profile 'worker' does not take http/grpc (use profile 'service' with kafka for both)" ;;
  cli)     (has http || has grpc || has kafka) && die "profile 'cli' only takes modules db and cache" ;;
esac

# ---------- flags for templates ----------
FLAGS="profile_$PROFILE"
for m in "${MODS[@]:-}"; do [ -n "$m" ] && FLAGS="$FLAGS $m"; done
(has http || has grpc) && FLAGS="$FLAGS serve"
{ [ "$PROFILE" = worker ] || has kafka; } && FLAGS="$FLAGS workercmd"
[ -n "$PRIVATE_MODULES" ] && FLAGS="$FLAGS private"
case "$PROFILE" in service) DEFAULT_CMD="serve" ;; worker) DEFAULT_CMD="worker" ;; cli) DEFAULT_CMD="--help" ;; esac
MIGRATION_TS="$(date +%s)"
export FLAGS MODULE BINARY PREFIX PROFILE PRIVATE_MODULES MIGRATION_TS DEFAULT_CMD

# ---------- collect source files ----------
sources=("$ASSETS/project")
for m in "${MODS[@]:-}"; do [ -n "$m" ] && sources+=("$ASSETS/modules/$m"); done
sources+=("$ASSETS/profiles/$PROFILE")
{ [ "$PROFILE" = service ] && has kafka; } && sources+=("$ASSETS/profiles/worker")

mkdir -p "$DEST"; DEST="$(cd "$DEST" && pwd)"
declare -a plan=()
for src in "${sources[@]}"; do
  [ -d "$src" ] || die "missing asset directory: $src"
  while IFS= read -r f; do
    rel="${f#"$src"/}"
    rel="${rel//\{\{MIGRATION_TS\}\}/$MIGRATION_TS}"
    plan+=("$f|$rel")
  done < <(find "$src" -type f | sort)
done

# ---------- refuse to clobber ----------
if [ "$FORCE" -eq 0 ]; then
  clash=0
  for p in "${plan[@]}"; do rel="${p#*|}"; [ -e "$DEST/$rel" ] && { echo "bootstrap: exists: $DEST/$rel" >&2; clash=1; }; done
  [ "$clash" -eq 0 ] || die "destination already has generated files; pass --force to overwrite"
fi

# ---------- render ----------
echo "bootstrap: module=$MODULE binary=$BINARY prefix=$PREFIX profile=$PROFILE modules=${MODULES:-none} dest=$DEST"
written=0
for p in "${plan[@]}"; do
  src="${p%%|*}"; rel="${p#*|}"
  out="$("$SKILL_DIR/scripts/render.sh" "$src")"
  if [ -z "$(printf '%s' "$out" | tr -d '[:space:]')" ]; then continue; fi   # fully conditional file → skip
  mkdir -p "$DEST/$(dirname "$rel")"
  printf '%s\n' "$out" > "$DEST/$rel"
  written=$((written+1))
done
ln -sfn AGENTS.md "$DEST/CLAUDE.md"
echo "bootstrap: wrote $written files"

# ---------- post-processing ----------
if command -v gofmt >/dev/null 2>&1; then (cd "$DEST" && gofmt -w ./cmd ./pkg ./main.go $( [ -d internal ] && echo ./internal )); fi
if [ "$TIDY" -eq 1 ] && command -v go >/dev/null 2>&1; then
  echo "bootstrap: go mod tidy"
  (cd "$DEST" && GOFLAGS=-mod=mod GOPRIVATE="$PRIVATE_MODULES" go mod tidy) || die "go mod tidy failed — fix go.mod and rerun 'go mod tidy'"
fi

cat <<MSG

Done. Next steps:
  cd $DEST
  make test            # unit tests
  make build           # bin/$BINARY
  make docker-build    # multi-stage image: tests → gosec → scratch
  ./bin/$BINARY $DEFAULT_CMD
MSG
has db && echo "  ./bin/$BINARY migrate   # apply migrations (needs ${PREFIX}_DB_* vars)"
echo "Environment prefix: ${PREFIX}_  (e.g. ${PREFIX}_LOG_LEVEL=debug). See README.md for the full list."
