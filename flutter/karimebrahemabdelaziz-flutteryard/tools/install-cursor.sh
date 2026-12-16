#!/usr/bin/env bash
# Install FlutterYard into a Cursor project.
#
#   tools/install-cursor.sh [target-project-dir]     install / update
#   tools/install-cursor.sh --check [dir]            report drift, change nothing
#   tools/install-cursor.sh --link  [dir]            symlink instead of copy
#
# Claude Code installs FlutterYard as a plugin, which lives in a plugin cache
# outside the project — invisible to Cursor. Cursor discovers skills and agents
# from the project's own .cursor/ directory, so the Cursor path has to
# materialise them there. That's all this script does.
#
# skills/ and agents/ are byte-identical in both harnesses (the Agent Skills
# format is shared), so nothing is transformed — only placed, plus a hooks.json
# that maps the same shell scripts onto Cursor's event names.

set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE=install
LINK=0
TARGET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --check) MODE=check ;;
    --link)  LINK=1 ;;
    -h|--help) sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "unknown flag: $1" >&2; exit 64 ;;
    *)  TARGET="$1" ;;
  esac
  shift
done
TARGET="${TARGET:-$PWD}"
TARGET="$(cd "$TARGET" 2>/dev/null && pwd)" || { echo "no such directory" >&2; exit 66; }

if [ "$TARGET" = "$SRC" ]; then
  echo "Refusing to install FlutterYard into itself. Pass your Flutter project's path." >&2
  exit 64
fi
if [ ! -f "$TARGET/pubspec.yaml" ]; then
  echo "⚠ $TARGET has no pubspec.yaml — this doesn't look like a Flutter project." >&2
  echo "  Continuing anyway; the hooks no-op outside Dart projects." >&2
fi

C="$TARGET/.cursor"
FY="$C/flutteryard"

say()  { printf '  %s\n' "$*"; }
diff_q() { ! diff -rq -x '.DS_Store' -x '.git' "$1" "$2" >/dev/null 2>&1; }

# ── check mode ────────────────────────────────────────────────────────────
if [ "$MODE" = check ]; then
  echo "FlutterYard · Cursor install check"
  echo "  source: $SRC"
  echo "  target: $TARGET"
  drift=0
  for pair in "skills:$C/skills" "agents:$C/agents" "hooks:$FY/hooks" \
              "shared:$FY/shared" "viewer:$FY/viewer" "tools:$FY/tools"; do
    name="${pair%%:*}"; dest="${pair#*:}"
    if [ ! -e "$dest" ]; then say "MISSING  $name → $dest"; drift=1
    elif [ -L "$dest" ]; then say "LINKED   $name → $(readlink "$dest")"
    elif diff_q "$SRC/$name" "$dest"; then say "DRIFTED  $name → $dest"; drift=1
    else say "OK       $name"
    fi
  done
  [ -f "$C/hooks.json" ] && say "OK       hooks.json present" || { say "MISSING  hooks.json"; drift=1; }
  if [ $drift -eq 0 ]; then echo "  → in sync"; exit 0; fi
  echo "  → out of sync. Re-run without --check to update."; exit 1
fi

# ── install ───────────────────────────────────────────────────────────────
echo "FlutterYard → Cursor"
echo "  source: $SRC"
echo "  target: $TARGET"
mkdir -p "$C" "$FY"

place() {                       # place <subdir> <dest>
  local name="$1" dest="$2"
  rm -rf "$dest"
  mkdir -p "$(dirname "$dest")"
  if [ "$LINK" = 1 ]; then
    ln -s "$SRC/$name" "$dest"; say "linked   $name → $dest"
  elif command -v rsync >/dev/null 2>&1; then
    rsync -a --delete --exclude '.DS_Store' --exclude '.git' \
          "$SRC/$name/" "$dest/"; say "copied   $name → $dest"
  else
    cp -R "$SRC/$name" "$dest"
    find "$dest" -name '.DS_Store' -delete 2>/dev/null || true
    say "copied   $name → $dest"
  fi
}

place skills "$C/skills"
place agents "$C/agents"
place hooks  "$FY/hooks"
place shared "$FY/shared"
# The viewer and its two entry points. `viewer` is what the hooks' event stream
# is rendered by; `tools` carries fy-viewer (start it) and fy-event (report the
# gates a hook cannot see). Neither is required for the gates to work.
place viewer "$FY/viewer"
place tools  "$FY/tools"
chmod +x "$FY"/hooks/*.sh "$FY"/tools/*.sh 2>/dev/null || true

# hooks.json — MERGE, never clobber. A project may already have its own hooks.
TPL="$SRC/cursor/hooks.template.json"
DEST="$C/hooks.json"

if [ ! -f "$DEST" ]; then
  cp "$TPL" "$DEST"
  say "wrote    .cursor/hooks.json"
elif command -v python3 >/dev/null 2>&1; then
  python3 - "$TPL" "$DEST" <<'PY'
import json, sys, shutil, datetime
tpl_p, dest_p = sys.argv[1], sys.argv[2]
tpl  = json.load(open(tpl_p))
dest = json.load(open(dest_p))

backup = dest_p + ".bak"
shutil.copy2(dest_p, backup)

dest.setdefault("version", tpl.get("version", 1))
dh = dest.setdefault("hooks", {})
added = kept = 0
for event, entries in tpl["hooks"].items():
    bucket = dh.setdefault(event, [])
    have = {e.get("command") for e in bucket if isinstance(e, dict)}
    for e in entries:
        if e["command"] in have:
            # refresh our own entry in place, leave everyone else's alone
            for i, ex in enumerate(bucket):
                if isinstance(ex, dict) and ex.get("command") == e["command"]:
                    bucket[i] = e
            kept += 1
        else:
            bucket.append(e); added += 1

json.dump(dest, open(dest_p, "w"), indent=2)
open(dest_p, "a").write("\n")
print(f"  merged   .cursor/hooks.json ({added} added, {kept} refreshed; backup at {backup})")
PY
else
  say "⚠ .cursor/hooks.json exists and python3 is unavailable — merge by hand."
  say "  template: $TPL"
fi

cat <<EOF

Done. In Cursor:
  • Skills   .cursor/skills/       16 · type / to invoke, or let the agent pick
  • Agents   .cursor/agents/        7 · delegated automatically or via /name
  • Hooks    .cursor/hooks.json     5 events wired to the same shell scripts
  • Viewer   .cursor/flutteryard/tools/fy-viewer.sh

Next:  open Cursor and run the onboard skill to write .flutteryard/profile.md
Watch: .cursor/flutteryard/tools/fy-viewer.sh $TARGET
Check: tools/install-cursor.sh --check $TARGET
EOF
