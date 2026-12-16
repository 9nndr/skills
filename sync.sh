#!/usr/bin/env bash
# Refresh the vendored skill packs from their upstream repos.
# Reads sources.tsv, re-clones every "vendored" row at the latest commit,
# drops .git, prunes files over 2 MB, and lists the linked-only rows.
set -uo pipefail
cd "$(dirname "$0")"

LIMIT_MB=2
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

tail -n +2 sources.tsv | while IFS=$'\t' read -r area repo mode licence commit; do
  [ -z "${area:-}" ] && continue
  if [ "$mode" != "vendored" ]; then
    echo "skip (linked only, check by hand): $repo  $licence"
    continue
  fi
  name="$(echo "$repo" | tr '/' '-' | tr '[:upper:]' '[:lower:]')"
  dest="$area/$name"
  echo "==> $repo -> $dest"
  rm -rf "$tmp/clone"
  if ! git clone -q --depth 1 --single-branch "https://github.com/$repo.git" "$tmp/clone"; then
    echo "    clone failed, left $dest as it is"
    continue
  fi
  rm -rf "$tmp/clone/.git"
  find "$tmp/clone" -type f -size "+${LIMIT_MB}M" ! -iname "LICENSE*" -delete
  rm -rf "$dest"
  mkdir -p "$area"
  mv "$tmp/clone" "$dest"
  new_commit="$(git ls-remote "https://github.com/$repo.git" HEAD | cut -c1-12)"
  echo "    was $commit, upstream now $new_commit"
done

echo
echo "Done. Review with: git status && git diff --stat"
echo "Then update the commit column in sources.tsv and commit."
