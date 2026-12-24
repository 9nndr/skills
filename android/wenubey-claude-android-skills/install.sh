#!/usr/bin/env bash
# Links these skills and agents where Claude Code discovers them.
# Links, not copies: pulling this repo updates every place they are installed.
#   ./install.sh                     every project on this machine (~/.claude)
#   ./install.sh --project <dir>     one project only (<dir>/.claude), e.g. from a git submodule
#   add --uninstall to either form to remove the links this script created
#   add tool names (e.g. wnb-android-release wnb-ci-doctor) to install or remove only those
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
target="${CLAUDE_HOME:-$HOME/.claude}"
uninstall=false
only=()
while [ $# -gt 0 ]; do
  case "$1" in
    --project) target="$(cd "${2:?--project needs a directory}" && pwd)/.claude"; shift 2 ;;
    --uninstall) uninstall=true; shift ;;
    -*) echo "unknown option: $1" >&2; exit 2 ;;
    *) only+=("$1"); shift ;;
  esac
done

wanted() { # name → true if no names were given or the name is in the list
  [ ${#only[@]} -eq 0 ] && return 0
  local n; for n in "${only[@]}"; do [ "$n" = "$1" ] && return 0; done
  return 1
}
skills_dir="$target/skills"
agents_dir="$target/agents"
mkdir -p "$skills_dir" "$agents_dir"

link() { # source target
  local src="$1" dst="$2"
  if [ -L "$dst" ]; then
    ln -sfn "$src" "$dst"
  elif [ -e "$dst" ]; then
    echo "skip  $dst (exists and is not a link — move it away to install this one)" >&2
    return
  else
    ln -s "$src" "$dst"
  fi
  echo "link  $dst -> $src"
}

unlink_if_ours() { # target
  local dst="$1"
  if [ -L "$dst" ] && [[ "$(readlink "$dst")" == "$repo"/* ]]; then
    rm "$dst"; echo "unlinked $dst"
  fi
}

if $uninstall; then
  for s in "$repo"/skills/*/; do wanted "$(basename "$s")" && unlink_if_ours "$skills_dir/$(basename "$s")"; done
  for a in "$repo"/agents/*.md; do wanted "$(basename "$a" .md)" && unlink_if_ours "$agents_dir/$(basename "$a")"; done
  exit 0
fi

for s in "$repo"/skills/*/; do wanted "$(basename "$s")" && link "${s%/}" "$skills_dir/$(basename "$s")"; done
for a in "$repo"/agents/*.md; do wanted "$(basename "$a" .md)" && link "$a" "$agents_dir/$(basename "$a")"; done
echo "Done. Start a new Claude Code session to pick them up."
