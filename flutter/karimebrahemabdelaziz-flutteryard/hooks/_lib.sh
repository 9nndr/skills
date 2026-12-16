#!/usr/bin/env bash
# FlutterYard hook helpers.
#
# Design rule: hooks must degrade to a silent no-op on any missing dependency.
# A hook that breaks someone's session is worse than a hook that doesn't run.

# Read a dot-path field out of the hook's stdin JSON.
#   json_field "$PAYLOAD" tool_input.file_path
# Prints the value, or nothing. Never fails the caller.
#
# Scalars only. A path that lands on an object or an array prints nothing, so
# that callers probing a list of candidate paths fall through to the next one
# instead of being handed `{"stdout":"…"}` as if it were the value. The two
# backends must agree on this or the same hook behaves differently depending on
# whether jq happens to be installed.
json_field() {
  local payload="$1" path="$2"
  if command -v jq >/dev/null 2>&1; then
    # Not `// empty`: that swallows a literal false along with null.
    printf '%s' "$payload" | jq -r --arg p "$path" '
      getpath($p | split(".")) as $v
      | if $v == null then empty
        elif ($v | type) == "object" or ($v | type) == "array" then empty
        else $v end
    ' 2>/dev/null
  elif command -v python3 >/dev/null 2>&1; then
    printf '%s' "$payload" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
for k in sys.argv[1].split("."):
    if isinstance(d, dict) and k in d:
        d = d[k]
    else:
        sys.exit(0)
if isinstance(d, bool):
    sys.stdout.write("true" if d else "false")   # jq spelling, not Pythons
elif d is not None and not isinstance(d, (dict, list)):
    sys.stdout.write(str(d))
' "$path" 2>/dev/null
  fi
}

# Pull the edited/read file path out of a hook payload, whichever harness and
# event it came from. Claude Code and Cursor both use tool_input.file_path for
# tool hooks, but Cursor's afterFileEdit puts it at the top level, and tool
# schemas have historically used other names. Try them in order.
hook_file_path() {
  local payload="$1" v
  for path in tool_input.file_path file_path tool_input.path tool_input.target_file tool_input.filePath; do
    v=$(json_field "$payload" "$path")
    [ -n "$v" ] && { printf '%s' "$v"; return 0; }
  done
  return 1
}

# Walk up from a directory to find the nearest pubspec.yaml. Prints the dir, or nothing.
find_package_root() {
  local d="${1:-$PWD}"
  [ -f "$d" ] && d=$(dirname "$d")
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    [ -f "$d/pubspec.yaml" ] && { printf '%s' "$d"; return 0; }
    d=$(dirname "$d")
  done
  return 1
}

# Resolve the toolchain the PROJECT pins, not whatever is first on PATH.
# A project pinned to Flutter 3.19 via fvm analyzed with a global 3.35 sdk
# produces confidently wrong errors, which is worse than no hook at all.
#   dart_cmd <path-in-project>   -> "fvm dart" | "dart" | ""
flutter_toolchain_prefix() {
  local root
  root=$(find_package_root "${1:-$PWD}") || root="$PWD"
  local d="$root"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    if [ -f "$d/.fvmrc" ] || [ -d "$d/.fvm" ]; then
      command -v fvm >/dev/null 2>&1 && { printf 'fvm '; return 0; }
      # fvm pinned but not installed: the local sdk symlink still works.
      [ -x "$d/.fvm/flutter_sdk/bin/dart" ] && { printf '%s/.fvm/flutter_sdk/bin/' "$d"; return 0; }
    fi
    [ -d "$d/.git" ] && break
    d=$(dirname "$d")
  done
  printf ''
}

dart_cmd() {
  local prefix; prefix=$(flutter_toolchain_prefix "${1:-$PWD}")
  case "$prefix" in
    'fvm ') printf 'fvm dart' ;;
    '')     command -v dart >/dev/null 2>&1 && printf 'dart' ;;
    *)      printf '%sdart' "$prefix" ;;
  esac
}

flutter_cmd() {
  local prefix; prefix=$(flutter_toolchain_prefix "${1:-$PWD}")
  case "$prefix" in
    'fvm ') printf 'fvm flutter' ;;
    '')     command -v flutter >/dev/null 2>&1 && printf 'flutter' ;;
    *)      printf '%sflutter' "$prefix" ;;
  esac
}

# True when this looks like a Flutter/Dart project at all.
is_dart_project() {
  find_package_root "${1:-$PWD}" >/dev/null 2>&1
}

# Path to the FlutterYard profile for the project containing $1. Prints path or nothing.
profile_path() {
  local root
  root=$(find_package_root "${1:-$PWD}") || return 1
  # In a melos monorepo the profile lives at the workspace root, not the package root.
  local d="$root"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    [ -f "$d/.flutteryard/profile.md" ] && { printf '%s' "$d/.flutteryard/profile.md"; return 0; }
    [ -d "$d/.git" ] && break
    d=$(dirname "$d")
  done
  printf '%s' "$root/.flutteryard/profile.md"
}

# ─────────────────────────────────────────────────────────────────────────
# Telemetry — structured events for the viewer
#
# Hooks sit exactly where the interesting things happen, so they are the event
# source. Each hook appends one JSON object per line to
# `.flutteryard/run/events.jsonl`, which `viewer/serve.dart` streams to a page.
#
# Three rules, in priority order:
#   1. Never break the hook. Every failure path here is silent.
#   2. Never block. Appends are O(one line); no locking, no network.
#   3. Never log. This emits *structured steps*, not console output — the whole
#      point of the viewer is that it is not a log tail.
# ─────────────────────────────────────────────────────────────────────────

# Directory for this project's run state. Prints path, or nothing if unusable.
# The argument is optional by design — callers may pass a root, or let it use $PWD.
# shellcheck disable=SC2120
fy_run_dir() {
  local root d
  root=$(find_package_root "${1:-$PWD}") || root="$PWD"
  d="$root"
  while [ -n "$d" ] && [ "$d" != "/" ]; do
    [ -d "$d/.flutteryard" ] && { printf '%s' "$d/.flutteryard/run"; return 0; }
    [ -d "$d/.git" ] && break
    d=$(dirname "$d")
  done
  printf '%s' "$root/.flutteryard/run"
}

# Append one event. Usage:
#   fy_event <kind> key=value key=value …
# Values are taken literally; keys must be bare identifiers. Numeric-looking
# and true/false values are emitted unquoted so the viewer can use them.
fy_event() {
  [ "${FY_TELEMETRY:-1}" = "0" ] && return 0
  local kind="$1"; shift || true
  local dir; dir=$(fy_run_dir) || return 0
  mkdir -p "$dir" 2>/dev/null || return 0
  local file="$dir/events.jsonl"

  # Cheap runaway guard: a pathological session shouldn't fill a disk.
  if [ -f "$file" ]; then
    local lines; lines=$(wc -l < "$file" 2>/dev/null | tr -d ' ')
    [ -n "$lines" ] && [ "$lines" -gt 5000 ] && return 0
  fi

  local sid="adhoc"
  [ -f "$dir/SESSION" ] && sid=$(cat "$dir/SESSION" 2>/dev/null || printf 'adhoc')

  if command -v python3 >/dev/null 2>&1; then
    FY_KIND="$kind" FY_SID="$sid" FY_FILE="$file" python3 - "$@" <<'PY' 2>/dev/null || true
import json, os, sys, time
now = time.time()
ev = {
    # Local time with its real offset. The viewer shows the wall clock the
    # developer is looking at, so this must not be UTC — and must not claim
    # to be, either.
    "ts": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(now))
          + ".%03d" % (int(now * 1000) % 1000)
          + time.strftime("%z", time.localtime(now)),
    "kind": os.environ["FY_KIND"],
    "session": os.environ["FY_SID"],
}
RESERVED = {"kind", "ts", "session"}   # a key=value must never shadow the envelope
for arg in sys.argv[1:]:
    if "=" not in arg:
        continue
    k, v = arg.split("=", 1)
    if k in RESERVED:
        k = "_" + k
    if v in ("true", "false"):
        ev[k] = (v == "true")
    else:
        try:
            ev[k] = int(v)
        except ValueError:
            try:
                ev[k] = float(v)
            except ValueError:
                ev[k] = v
with open(os.environ["FY_FILE"], "a") as f:
    f.write(json.dumps(ev, ensure_ascii=False) + "\n")
PY
  fi
  return 0
}

# Start a fresh run: new session id, truncate the stream. The viewer treats a
# session.start event as "clear and begin again".
fy_event_session() {
  [ "${FY_TELEMETRY:-1}" = "0" ] && return 0
  local dir; dir=$(fy_run_dir) || return 0
  mkdir -p "$dir" 2>/dev/null || return 0
  local sid="${1:-}"
  [ -n "$sid" ] || sid="s$(date +%s)"
  printf '%s' "$sid" > "$dir/SESSION" 2>/dev/null || true
  : > "$dir/events.jsonl" 2>/dev/null || true
  fy_event session.start "harness=$(fy_harness)" "project=$(basename "$(find_package_root "$PWD" 2>/dev/null || printf "%s" "$PWD")")" "$@"
}

# ─────────────────────────────────────────────────────────────────────────
# Harness adapter
#
# The same hook logic runs under Claude Code and Cursor. They agree on the
# input side — JSON on stdin, `tool_input.file_path` in the same place — and
# disagree on the output side:
#
#   Claude Code   exit 2 + stderr  = block; exit 0 + stderr = advisory
#   Cursor        JSON on stdout   = {"permission":"deny"} | {"additional_context":…}
#
# Everything below is the only place that difference is expressed. Hooks call
# fy_deny / fy_note / fy_allow / fy_context / fy_followup and stay portable.
# ─────────────────────────────────────────────────────────────────────────

# Cursor sets CURSOR_VERSION in every hook process; Claude Code does not.
# Override with FY_HARNESS=cursor|claude for testing.
fy_harness() {
  if [ -n "${FY_HARNESS:-}" ]; then printf '%s' "$FY_HARNESS"; return; fi
  if [ -n "${CURSOR_VERSION:-}" ]; then printf 'cursor'; else printf 'claude'; fi
}

# JSON-encode a string (including the surrounding quotes).
json_str() {
  if command -v python3 >/dev/null 2>&1; then
    printf '%s' "$1" | python3 -c 'import json,sys; sys.stdout.write(json.dumps(sys.stdin.read()))'
  elif command -v jq >/dev/null 2>&1; then
    printf '%s' "$1" | jq -Rs .
  else
    # Last-resort escaping: quotes, backslashes, newlines.
    printf '"%s"' "$(printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{printf "%s\\n", $0}')"
  fi
}

# Refuse the tool call outright. Valid on PreToolUse (both harnesses) and on
# Claude Code's PostToolUse. Under Cursor, postToolUse CANNOT deny — callers on
# that event must use fy_note instead. See docs/cursor.md § "The one real gap".
fy_deny() {
  local msg="$*"
  if [ "$(fy_harness)" = "cursor" ]; then
    printf '{"permission":"deny","agent_message":%s,"user_message":%s}\n' \
      "$(json_str "$msg")" "$(json_str "FlutterYard blocked this — see the agent message.")"
    exit 0
  fi
  printf '%s\n' "$msg" >&2
  exit 2
}

# Explicitly permit. Cursor prefers an explicit allow on pre* hooks; Claude Code
# treats a silent exit 0 as allow.
fy_allow() {
  [ "$(fy_harness)" = "cursor" ] && printf '{"permission":"allow"}\n'
  exit 0
}

# Put a message in front of the agent without stopping anything.
# Claude Code: stderr on exit 0. Cursor: additional_context.
fy_note() {
  local msg="$*"
  if [ "$(fy_harness)" = "cursor" ]; then
    printf '{"additional_context":%s}\n' "$(json_str "$msg")"
    exit 0
  fi
  printf '%s\n' "$msg" >&2
  exit 0
}

# Session-start context. Claude Code reads stdout; Cursor wants a JSON field.
fy_context() {
  local msg="$*"
  if [ "$(fy_harness)" = "cursor" ]; then
    printf '{"additional_context":%s}\n' "$(json_str "$msg")"
  else
    printf '%s\n' "$msg"
  fi
  exit 0
}

# Refuse to let the agent finish, and tell it what to do next.
# Claude Code Stop: exit 2 + stderr. Cursor stop: {"followup_message": …}
fy_followup() {
  local msg="$*"
  if [ "$(fy_harness)" = "cursor" ]; then
    printf '{"followup_message":%s}\n' "$(json_str "$msg")"
    exit 0
  fi
  printf '%s\n' "$msg" >&2
  exit 2
}

# Post-write enforcement, where the two harnesses genuinely differ.
#
# Claude Code's PostToolUse can block (exit 2). Cursor's postToolUse is
# read-only — its output schema has no `permission` field — so the same finding
# degrades to a strongly-worded context injection there, and `stop-gate.sh` is
# what actually stops the agent finishing with a broken tree.
#
# This is the one place FlutterYard is weaker under Cursor, and it is stated
# rather than hidden.
fy_enforce() {
  if [ "$(fy_harness)" = "cursor" ]; then
    fy_note "$*

(Cursor cannot block on postToolUse. Fix this now — the stop gate will refuse
to let the task finish while the analyzer is red.)"
  else
    fy_deny "$@"
  fi
}

# Backwards-compatible aliases used by the original Claude-Code-only hooks.
block()  { fy_deny "$@"; }
advise() { fy_note "$@"; }
