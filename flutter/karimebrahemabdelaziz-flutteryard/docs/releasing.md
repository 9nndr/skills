# Releasing FlutterYard

One command cuts a release. One push publishes it.

```bash
tools/release.sh 0.2.0 --dry-run     # see every change, write nothing
tools/release.sh 0.2.0               # bump, changelog, commit, tag
git push --follow-tags origin main   # ← this is the step that publishes
```

`release.sh` deliberately does not push. Pushing the tag is what makes the release public, and
that stays a human decision.

## What a version means here

FlutterYard is a kit of skills, agents and hooks, not a library with an API. SemVer still applies —
the contract is just different. The question is *what breaks for someone who upgrades without
reading anything.*

| | Breaks a user's setup? | Examples |
|---|---|---|
| **Major** `1.0.0` | Yes | A skill or agent removed or renamed · a hook bound to a different harness event · `hooks.json` restructured · `install-cursor.sh` changing where it materialises files · a profile-schema change that invalidates existing `.flutteryard/profile.md` |
| **Minor** `0.2.0` | No | A new skill, agent or hook · a new gate · a new rule in `analysis_options.flutteryard.yaml` that only warns · new `references/` · viewer features |
| **Patch** `0.1.1` | No | Prose fixes in a `SKILL.md` · a hook bug · a false positive in `check_widgets.dart` · docs and site copy |

Pre-`1.0.0`, minor bumps may still carry breaking changes — but say so at the top of the CHANGELOG
entry, in bold, and explain the migration.

A rule that *newly blocks* work someone was previously allowed to do is a breaking change even
though nothing was removed. `widget-structure` gaining a rule is the case to watch.

## The four places a version lives

```
.claude-plugin/plugin.json        version
.claude-plugin/marketplace.json   metadata.version
.claude-plugin/marketplace.json   plugins[0].version
CHANGELOG.md                      the newest ## [x.y.z] heading
```

Never edit these by hand. `tools/release.sh` writes all four together, and
`.github/scripts/check_version.py` fails CI on every push if they disagree — so a hand-edit is
caught, not shipped.

## What the tag triggers

Pushing `vX.Y.Z` starts two workflows, in parallel:

| Workflow | Does |
|---|---|
| `release.yml` | Asserts the tag matches the manifests, extracts that version's CHANGELOG section, and creates the GitHub Release. A tag containing `-alpha`, `-beta` or `-rc` is marked a pre-release automatically |
| `pages.yml` | Stamps the version into `site/docs.html`, checks every link resolves, and deploys `site/` to GitHub Pages |

The docs site tracks **releases, not commits** — a merge to `main` does not change the published
site. To fix a typo on the live site without cutting a release, run `pages.yml` via
**Actions → Deploy docs site → Run workflow**.

## Checklist

Before you run the script:

- [ ] `## [Unreleased]` in `CHANGELOG.md` describes what actually changed, in user-facing terms
- [ ] CI is green on `main`
- [ ] A new or changed skill is listed in `README.md` **and** `site/docs.html`
- [ ] A new or changed hook is wired in **both** `hooks/hooks.json` and `cursor/hooks.template.json`
      (CI enforces this, but check before you tag)
- [ ] `tools/install-cursor.sh` was run against a real Flutter project at least once
- [ ] The version bump matches the table above

After you push:

- [ ] `release.yml` and `pages.yml` both went green
- [ ] The GitHub Release notes read correctly
- [ ] <https://karimebrahemabdelaziz.github.io/FlutterYard/> shows the new version
- [ ] `/plugin marketplace add KarimEbrahemAbdelaziz/FlutterYard` installs the new version cleanly

## If something goes wrong

**Before pushing** — nothing is public yet, so undo locally:

```bash
git tag -d v0.2.0
git reset --hard HEAD~1
```

**After pushing** — do not delete or move the tag. Someone may already have installed it. Fix
forward with a patch release:

```bash
tools/release.sh 0.2.1
git push --follow-tags origin main
```

If the release is genuinely unsafe, mark the GitHub Release as a pre-release or delete the
*Release* (keeping the tag), then ship the fix.

## First release setup

Once, in the repository settings:

1. **Settings → Pages → Build and deployment → Source: GitHub Actions.** Without this, `pages.yml`
   fails at the deploy step.

2. **Allow tags to deploy to the `github-pages` environment.** Selecting *GitHub Actions* above
   makes GitHub create a `github-pages` environment whose deployment rule permits **the default
   branch only**. Because this site deploys from a tag, the first release fails at the deploy step
   — after `build` has already succeeded — with:

   > Tag "v0.1.0" is not allowed to deploy to github-pages due to environment protection rules.

   Fix it in **Settings → Environments → github-pages → Deployment branches and tags → Add rule**,
   choosing **Tag** and the pattern `v*`. Or from the CLI:

   ```bash
   gh api --method POST \
     repos/OWNER/REPO/environments/github-pages/deployment-branch-policies \
     -f name='v*' -f type='tag'
   ```

   Verify both rules are present — the `main` branch rule is what lets `workflow_dispatch` deploy:

   ```bash
   gh api repos/OWNER/REPO/environments/github-pages/deployment-branch-policies \
     --jq '.branch_policies[] | "\(.type)\t\(.name)"'
   #   branch  main
   #   tag     v*
   ```

   This is a one-time setting, not a workflow change. Re-run the failed deploy afterwards —
   nothing needs re-tagging.

3. **Settings → Actions → General → Workflow permissions:** read and write, so `release.yml` can
   create the Release.

4. Optionally enable **Discussions**, which the issue-template config links to.
