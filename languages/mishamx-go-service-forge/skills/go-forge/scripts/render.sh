#!/usr/bin/env bash
# render.sh — renders one go-forge template to stdout.
#
# Template syntax (line-based; a directive must be alone on its line):
#   {{#if db}}            block is kept when flag "db" is enabled
#   {{#if http grpc}}     kept when ANY of the listed flags is enabled
#   {{#unless cli}}       kept when NONE of the listed flags is enabled
#   {{else}}              inverts the innermost block
#   {{/if}}               closes the innermost block
#   {{NAME}}              replaced with the value of environment variable NAME
#
# Flags come from the FLAGS environment variable (space or comma separated).
# Substituted variables: MODULE BINARY PREFIX PROFILE GO_VERSION PRIVATE_MODULES
# MIGRATION_TS DEFAULT_CMD and every variable starting with V_.
#
# Usage:
#   FLAGS="db http service serve" MODULE=example.com/org/svc BINARY=svc PREFIX=SVC \
#     scripts/render.sh assets/project/Dockerfile > Dockerfile
set -euo pipefail

tpl="${1:?usage: render.sh <template-file>}"
[ -f "$tpl" ] || { echo "render: no such template: $tpl" >&2; exit 1; }

# 1. Conditional blocks.
rendered="$(awk -v flags="${FLAGS:-}" '
BEGIN {
  n = split(flags, a, /[ ,]+/)
  for (i = 1; i <= n; i++) if (a[i] != "") F[a[i]] = 1
  depth = 0; skip[0] = 0
}
function anyflag(expr,    m, p, i) {
  m = split(expr, p, /[ ,]+/)
  for (i = 1; i <= m; i++) if (p[i] != "" && (p[i] in F)) return 1
  return 0
}
function trim(s) { sub(/^[ \t]+/, "", s); sub(/[ \t\r]+$/, "", s); return s }
function fail(msg) { printf("render: %s at line %d of %s\n", msg, NR, FILENAME) > "/dev/stderr"; exit 1 }
{
  line = $0; t = trim(line)
  if (t ~ /^\{\{#if [^}]+\}\}$/) {
    e = t; sub(/^\{\{#if /, "", e); sub(/\}\}$/, "", e)
    depth++; cond[depth] = anyflag(e); skip[depth] = skip[depth-1] || !cond[depth]; next
  }
  if (t ~ /^\{\{#unless [^}]+\}\}$/) {
    e = t; sub(/^\{\{#unless /, "", e); sub(/\}\}$/, "", e)
    depth++; cond[depth] = !anyflag(e); skip[depth] = skip[depth-1] || !cond[depth]; next
  }
  if (t == "{{else}}") {
    if (depth == 0) fail("{{else}} without {{#if}}")
    cond[depth] = !cond[depth]; skip[depth] = skip[depth-1] || !cond[depth]; next
  }
  if (t == "{{/if}}") {
    if (depth == 0) fail("{{/if}} without {{#if}}")
    depth--; next
  }
  if (!skip[depth]) print line
}
END { if (depth != 0) { printf("render: unclosed {{#if}} in %s\n", FILENAME) > "/dev/stderr"; exit 1 } }
' "$tpl")"

# 2. Variable substitution.
sed_expr=""
for name in MODULE BINARY PREFIX PROFILE GO_VERSION PRIVATE_MODULES MIGRATION_TS DEFAULT_CMD $(compgen -v | grep -E '^V_' || true); do
  value="${!name:-}"
  [ -n "$value" ] || continue
  # escape sed specials in the replacement: \ | &
  value="$(printf '%s' "$value" | sed -e 's/[\\|&]/\\&/g')"
  sed_expr="$sed_expr -e s|{{$name}}|$value|g"
done
# shellcheck disable=SC2086
out="$(printf '%s\n' "$rendered" | sed $sed_expr)"

# 3. Guard: no placeholder may survive rendering.
if printf '%s' "$out" | grep -nE '\{\{[A-Z_]+\}\}' >&2; then
  echo "render: unresolved placeholders in $tpl (see above)" >&2
  exit 1
fi

printf '%s\n' "$out"
