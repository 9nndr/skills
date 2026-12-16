#!/usr/bin/env bash
# Cut a FlutterYard release.
#
#   tools/release.sh 0.2.0              bump, changelog, commit, tag
#   tools/release.sh 0.2.0 --dry-run    show every change, write nothing
#   tools/release.sh 0.2.0 --yes        skip the empty-changelog confirmation
#
# The version lives in four places and they must never drift, so nothing here is
# meant to be done by hand:
#
#   .claude-plugin/plugin.json        version
#   .claude-plugin/marketplace.json   metadata.version
#   .claude-plugin/marketplace.json   plugins[0].version
#   CHANGELOG.md                      ## [Unreleased] → ## [x.y.z] - YYYY-MM-DD
#
# This script never pushes. It prints the push command and stops, because pushing
# the tag is what fires the Pages deploy and creates the public GitHub Release.
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VERSION=""
DRY=0
YES=0

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run|-n) DRY=1 ;;
    --yes|-y) YES=1 ;;
    -h|--help) sed -n '2,/^[^#]/p' "${BASH_SOURCE[0]}" | grep '^#' | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "unknown flag: $1" >&2; exit 64 ;;
    *)  VERSION="$1" ;;
  esac
  shift
done

die() { printf '\033[31m✗\033[0m %s\n' "$*" >&2; exit 1; }
ok()  { printf '\033[32m✓\033[0m %s\n' "$*"; }
say() { printf '  %s\n' "$*"; }

# ── validate ──────────────────────────────────────────────────────────────
[ -n "$VERSION" ] || die "usage: tools/release.sh <x.y.z> [--dry-run]"
VERSION="${VERSION#v}"

echo "$VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$' \
  || die "not semver: $VERSION  (expected x.y.z, optionally -beta.1)"

TAG="v$VERSION"
CURRENT="$(python3 -c "import json;print(json.load(open('.claude-plugin/plugin.json'))['version'])")"

echo
echo "FlutterYard release"
say "current:  $CURRENT"
say "new:      $VERSION"
say "tag:      $TAG"
[ "$DRY" = 1 ] && say "mode:     DRY RUN — nothing will be written"
echo

[ "$CURRENT" = "$VERSION" ] && die "$VERSION is already the current version"

if [ -d .git ]; then
  git rev-parse -q --verify "refs/tags/$TAG" >/dev/null && die "tag $TAG already exists"
  branch="$(git rev-parse --abbrev-ref HEAD)"
  [ "$branch" = "main" ] || say "⚠ on branch '$branch', not main"
  if [ -n "$(git status --porcelain)" ] && [ "$DRY" = 0 ]; then
    die "working tree is dirty — commit or stash first"
  fi
fi

grep -q '^## \[Unreleased\]' CHANGELOG.md || die "CHANGELOG.md has no ## [Unreleased] section"

unreleased="$(awk '/^## \[Unreleased\]/{f=1;next} /^## \[/{f=0} f' CHANGELOG.md | grep -v '^\s*$' || true)"
if [ -z "$unreleased" ]; then
  say "⚠ ## [Unreleased] is empty — the release notes will be too."
  if [ "$DRY" = 0 ] && [ "$YES" = 0 ]; then
    if [ -t 0 ]; then
      printf '  continue anyway? [y/N] '
      reply=""
      read -r reply || true
      case "$reply" in y|Y|yes|Yes) ;; *) die "aborted" ;; esac
    else
      die "## [Unreleased] is empty and stdin is not a terminal — pass --yes to proceed"
    fi
  fi
fi

# ── apply ─────────────────────────────────────────────────────────────────
DATE="$(date +%Y-%m-%d)"

apply() {
  python3 - "$VERSION" "$DATE" "$DRY" <<'PY'
import json, pathlib, re, sys

version, date, dry = sys.argv[1], sys.argv[2], sys.argv[3] == "1"

def write(path, text):
    if not dry:
        pathlib.Path(path).write_text(text)
    print(f"  {'would update' if dry else 'updated'}  {path}")

# plugin.json — preserve key order and formatting by patching the raw text.
p = ".claude-plugin/plugin.json"
raw = pathlib.Path(p).read_text()
new = re.sub(r'("version"\s*:\s*")[^"]+(")', rf'\g<1>{version}\g<2>', raw, count=1)
assert json.loads(new)["version"] == version, "plugin.json version not patched"
write(p, new)

# marketplace.json — two version fields, both bumped.
m = ".claude-plugin/marketplace.json"
raw = pathlib.Path(m).read_text()
new, n = re.subn(r'("version"\s*:\s*")[^"]+(")', rf'\g<1>{version}\g<2>', raw)
assert n == 2, f"expected 2 version fields in marketplace.json, patched {n}"
d = json.loads(new)
assert d["metadata"]["version"] == version and d["plugins"][0]["version"] == version
write(m, new)

# CHANGELOG — open a fresh Unreleased, close the old one as this release.
c = "CHANGELOG.md"
raw = pathlib.Path(c).read_text()
assert f"## [{version}]" not in raw, f"CHANGELOG already has a [{version}] section"
new = raw.replace(
    "## [Unreleased]",
    f"## [Unreleased]\n\n## [{version}] - {date}",
    1,
)

# Refresh the link references at the foot of the file.
repo = "https://github.com/KarimEbrahemAbdelaziz/FlutterYard"
prev = re.findall(r"^## \[(\d+\.\d+\.\d+[^\]]*)\]", raw, re.M)
prev = prev[0] if prev else None

new = re.sub(r"^\[Unreleased\]:.*$", f"[Unreleased]: {repo}/compare/v{version}...HEAD", new, flags=re.M)
link = (f"[{version}]: {repo}/compare/v{prev}...v{version}" if prev
        else f"[{version}]: {repo}/releases/tag/v{version}")
new = re.sub(r"^(\[Unreleased\]:.*)$", rf"\1\n{link}", new, count=1, flags=re.M)
write(c, new)
PY
}

apply

if [ "$DRY" = 1 ]; then
  echo
  ok "dry run complete — nothing written"
  echo
  say "run without --dry-run to apply, commit and tag."
  exit 0
fi

# ── verify ────────────────────────────────────────────────────────────────
python3 .github/scripts/check_version.py "$TAG" || die "post-bump consistency check failed"
python3 .github/scripts/check_hooks.py         >/dev/null || die "hook parity check failed"
python3 .github/scripts/check_site.py          >/dev/null || die "site link check failed"
ok "all consistency checks pass"

# ── commit + tag ──────────────────────────────────────────────────────────
if [ -d .git ]; then
  git add .claude-plugin/plugin.json .claude-plugin/marketplace.json CHANGELOG.md
  git commit -m "release: $TAG"
  git tag -a "$TAG" -m "FlutterYard $TAG"
  ok "committed and tagged $TAG"
  echo
  echo "Next — this is the step that publishes:"
  echo
  say "git push --follow-tags origin main"
  echo
  say "Pushing $TAG fires two workflows:"
  say "  · release.yml  → creates the GitHub Release from the CHANGELOG section"
  say "  · pages.yml    → deploys site/ to GitHub Pages"
  echo
else
  ok "files bumped (not a git repository, so nothing was committed)"
fi
