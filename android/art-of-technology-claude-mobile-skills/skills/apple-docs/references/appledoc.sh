#!/bin/sh
# appledoc — read Apple developer documentation from the terminal.
#
# The developer.apple.com HTML pages for /documentation/ and /design/ are JavaScript
# shells. This wraps the DocC JSON endpoints that serve the real content.
#
# Requires: curl, jq. No network calls beyond developer.apple.com.
# Everything here is a thin wrapper — see references/endpoints.md and
# references/jq-recipes.md for the raw calls, which are the real interface.

set -eu

BASE="https://developer.apple.com/tutorials/data"
CACHE="${APPLEDOC_CACHE:-${TMPDIR:-/tmp}/appledoc}"
mkdir -p "$CACHE"

die() { printf '%s\n' "$*" >&2; exit 1; }

command -v curl >/dev/null 2>&1 || die "appledoc: curl not found"
command -v jq   >/dev/null 2>&1 || die "appledoc: jq not found"

# Shared content flattener. Written once, used by every subcommand.
FLAT="$CACHE/flat.jq"
cat > "$FLAT" <<'JQ'
def txt($refs):
  [ .. | objects |
    if   .type=="text"      then .text
    elif .type=="codeVoice" then "`" + .code + "`"
    elif .type=="link"      then (.title // .destination)
    elif .type=="reference" then ($refs[.identifier].title // $refs[.identifier].url // .identifier)
    else empty end ] | join("");
JQ

# fetch URL OUTFILE — fails loudly on non-200, because a 404 returns HTML, not JSON.
fetch() {
  _code=$(curl -sS -o "$2" -w '%{http_code}' "$1") || die "appledoc: fetch failed: $1"
  [ "$_code" = 200 ] || die "appledoc: HTTP $_code for $1
  A 404 usually means the path is wrong, not that the symbol is gone.
  Try: appledoc search <framework> <term>"
}

usage() {
  cat <<'EOF'
usage:
  appledoc show   <path>                 symbol, article, or framework page
  appledoc body   <path>                 full discussion / article body
  appledoc topics <path>                 child pages (table of contents)
  appledoc search <framework> <term>     grep a framework's symbol index
  appledoc index  [term]                 list the 390 frameworks, optionally filtered
  appledoc hig    <page>                 a Human Interface Guidelines page

<path> is the docs URL with everything up to /documentation/ removed:
  https://developer.apple.com/documentation/uikit/uiviewcontroller/viewwillappear(_:)
  -> uikit/uiviewcontroller/viewwillappear(_:)

examples:
  appledoc show   "uikit/uiviewcontroller/viewwillappear(_:)"
  appledoc show   swiftui
  appledoc body   "uikit/uiviewcontroller/viewisappearing(_:)"
  appledoc topics swiftui
  appledoc search uikit viewDidLoad
  appledoc index  store
  appledoc hig    app-icons

env:
  APPLEDOC_CACHE   where to keep downloaded JSON (default $TMPDIR/appledoc)
EOF
}

cmd_show() {
  [ $# -ge 1 ] || die "appledoc show: need a path"
  f="$CACHE/show.json"
  fetch "$BASE/documentation/$1.json" "$f"
  jq -r 'include "flat"; .references as $r
    | ((.metadata.roleHeading // "Page") + ": " + .metadata.title),
      "",
      (.abstract | txt($r)),
      "",
      (.primaryContentSections[]? | select(.kind=="declarations")
        | .declarations[] | (.tokens | map(.text) | join(""))),
      ( if (.metadata.platforms? // []) | length > 0 then
          "", ([ .metadata.platforms[]
                 | "\(.name) \(.introducedAt // "—")"
                   + (if .deprecatedAt then " DEPRECATED@\(.deprecatedAt)" else "" end)
                   + (if .beta then " BETA" else "" end)
                   + (if .unavailable then " UNAVAILABLE" else "" end) ] | join(" · "))
        else empty end ),
      ( if [.primaryContentSections[]? | select(.kind=="parameters")] | length > 0 then
          "", "Parameters:",
          (.primaryContentSections[] | select(.kind=="parameters") | .parameters[]
            | "  " + .name + ": " + (.content | txt($r)))
        else empty end ),
      ( if (.seeAlsoSections? // []) | length > 0 then
          "", "See also:",
          (.seeAlsoSections[] | .identifiers[] | "  " + ($r[.].title // .))
        else empty end )
    ' -L "$CACHE" "$f"
}

cmd_body() {
  [ $# -ge 1 ] || die "appledoc body: need a path"
  f="$CACHE/body.json"
  fetch "$BASE/documentation/$1.json" "$f"
  render_body "$f"
}

# render_body FILE — discussion / article body, with headings, code, asides and tables.
render_body() {
  jq -r 'include "flat"; .references as $r
    | .primaryContentSections[]? | select(.kind=="content") | .content[]
    | if   .type=="heading"     then "\n## " + .text
      elif .type=="codeListing" then "```\n" + (.code | join("\n")) + "\n```"
      elif .type=="aside"       then "> " + ((.style // "note") | ascii_upcase) + ": " + (. | txt($r))
      elif .type=="table"       then ([ .rows[] | [ .[] | txt($r) ] | join(" | ") ] | join("\n"))
      else (. | txt($r)) end
    ' -L "$CACHE" "$1"
}

cmd_topics() {
  [ $# -ge 1 ] || die "appledoc topics: need a path"
  f="$CACHE/topics.json"
  fetch "$BASE/documentation/$1.json" "$f"
  jq -r '.references as $r
    | .topicSections[]?
    | ("## " + (if (.title // "") == "" then "(untitled)" else .title end)),
      (.identifiers[] | "  " + ($r[.].title // .) + "  ->  " + ($r[.].url // "?"))
    ' -L "$CACHE" "$f"
}

cmd_search() {
  [ $# -ge 2 ] || die "appledoc search: need <framework> <term>"
  fw=$(printf '%s' "$1" | tr 'A-Z' 'a-z')
  term="$2"
  f="$CACHE/index-$fw.json"
  # These indexes are megabytes; cache aggressively.
  [ -s "$f" ] || fetch "$BASE/index/$fw" "$f"
  jq -r --arg t "$term" '
    [ .interfaceLanguages.swift[]?
      | recurse(.children[]?)
      | select(.path? and (.title | test($t; "i")))
      | "\(.type)\t\(.title)\t\(.path)" ]
    | unique | .[]' "$f"
}

cmd_index() {
  f="$CACHE/technologies.json"
  [ -s "$f" ] || fetch "$BASE/documentation/technologies.json" "$f"
  jq -r '.references | to_entries[]
         | select(.value.url? and (.value.url | test("^/documentation/[a-zA-Z0-9-]+$")))
         | .value.title' "$f" | sort -u | {
    if [ $# -ge 1 ]; then grep -i -- "$1" || die "appledoc index: no framework matching '$1'"; else cat; fi
  }
}

cmd_hig() {
  [ $# -ge 1 ] || die "appledoc hig: need a page (try: appledoc hig foundations)"
  f="$CACHE/hig.json"
  fetch "$BASE/design/human-interface-guidelines/$1.json" "$f"
  jq -r '"# " + .metadata.title, ""' "$f"
  render_body "$f"
}

[ $# -ge 1 ] || { usage; exit 2; }
sub="$1"; shift
case "$sub" in
  show)          cmd_show   "$@" ;;
  body)          cmd_body   "$@" ;;
  topics)        cmd_topics "$@" ;;
  search)        cmd_search "$@" ;;
  index)         cmd_index  "$@" ;;
  hig)           cmd_hig    "$@" ;;
  -h|--help|help) usage ;;
  *)             usage; exit 2 ;;
esac
