---
name: wnb-android-release
description: Ship a new version of an Android app to Google Play through a tag-driven GitHub Actions release pipeline. Use when the user asks to release, ship, publish, tag or "push a new version" to the Play Store, or asks what would go into the next release. Checks that main is green, proposes the next semantic version and player-facing release notes, tags and pushes after confirmation, then watches the upload and explains the production approval step. If the project has no release pipeline yet, use the wnb-android-cicd-setup skill first.
---

# Android release

Works in any Android repo that releases by **pushing an annotated version tag** to a GitHub Actions
workflow that builds a signed bundle and uploads it to Play (the pipeline `wnb-android-cicd-setup`
installs). Pushing a tag uploads to the user's Play account, so it always needs the user's
explicit go-ahead for that specific version.

## Project settings

Read `.claude/android-tooling.json` from the repo root if it exists and use its `release` section.
For anything missing, discover it:

| Setting | Default | Discover from |
|---|---|---|
| `release.workflow` | `release.yml` | the workflow in `.github/workflows/` triggered by `push: tags` |
| `release.uploadJob` / `productionJob` | job `name:`s in that workflow | the job that runs `publish…Bundle` / `promote…Artifact` |
| `release.environment` | `production` | `environment:` of the promotion job |
| `release.track` | `internal` | `track.set(...)` in the `play { }` block of the app's `build.gradle.kts` |
| `release.tagPrefix` | `v` | the tag filter in the workflow's `on.push.tags` |
| `release.versionCodeFormula` | `major*10000 + minor*100 + patch` | how `versionCode` is computed in `build.gradle.kts` |
| `release.secrets` | the `secrets.*` names the workflow uses | `grep -o 'secrets\.[A-Z_]*' <workflow>` |
| `ci.workflow` | `ci.yml` | the workflow triggered by `push`/`pull_request` on main |

If there is no tag-triggered release workflow, stop and offer the `wnb-android-cicd-setup` skill.

## 0. Preconditions — stop and report if any fails

```bash
git status --porcelain            # must be empty
git rev-parse --abbrev-ref HEAD   # must be main (or the repo's default branch)
git fetch --tags origin && git status -sb | head -1   # must not be behind origin
gh run list --workflow <ci.workflow> --branch main --limit 1 --json headSha,conclusion,url
gh secret list                    # every name in release.secrets must exist; never print values
```

The latest CI run must be for `git rev-parse HEAD` and have `conclusion: success`. If it is still
running, wait; if it failed, do not release — hand the run to the `wnb-ci-doctor` agent.

## 1. Work out what is being released

```bash
last=$(git describe --tags --abbrev=0 --match '<tagPrefix>[0-9]*.[0-9]*.[0-9]*')   # may not exist yet
git log "$last"..HEAD --format='%h %s'      # or: git log --format='%h %s' for the first release
```

No commits since the last tag → nothing to release; say so and stop.

Propose the next version from the commit subjects (conventional commits):

| Commits since last tag | Bump |
|---|---|
| any `feat:` | minor (`1.0.1` → `1.1.0`) |
| only `fix:`, `perf:` or `refactor:` that users can notice | patch (`1.0.1` → `1.0.2`) |
| only `ci:`, `docs:`, `test:`, `build:`, `chore:` | nothing user-facing — ask whether a release is wanted |

Compute the new versionCode with the project's formula and check it is greater than the last
tag's. With the default formula, `minor` and `patch` must stay below 100.

## 2. Draft release notes for users

- Plain language for the app's users: what they can now do or what got better. No commit hashes,
  class names, "refactor", "CI" or "lint".
- One to three short sentences, **at most 500 characters** (Play's limit per language).

Show the user the version, versionCode, commit list and notes, and **ask for confirmation**.
Apply their edits.

## 3. Tag and push (only after the user says yes)

```bash
git tag -a "<tagPrefix>X.Y.Z" -m "<release notes>"
git push origin "<tagPrefix>X.Y.Z"
```

Never move, delete or re-push an existing tag. If something went wrong after the push, fix forward
with the next patch version.

## 4. Watch the upload and report

```bash
run=$(gh run list --workflow <release.workflow> --limit 1 --json databaseId --jq '.[0].databaseId')
gh run view "$run" --json jobs --jq '.jobs[] | .name + " → " + .status + "/" + (.conclusion // "-")'
```

Poll until the **upload job** has a conclusion — the run as a whole stays `waiting` on the
production approval.

- **Success:** confirm Play accepted it from the job log
  (`gh api "repos/{owner}/{repo}/actions/jobs/<job_id>/logs" | grep "in track '<track>'"` should show
  `Updating [completed] release (<applicationId>:[<versionCode>]) in track '<track>'`). Report the
  GitHub release URL (`gh release view <tag> --json url`) and how to promote: run page →
  **Review deployments** → `<environment>` → **Approve and deploy**. Google reviews the update
  before users get it.
- **Failure:** do not retry blindly; hand the run ID to the `wnb-ci-doctor` agent and report its diagnosis.

Do not approve the production deployment yourself unless the user explicitly asks for this
release. If they do:

```bash
env_id=$(gh api "repos/{owner}/{repo}/actions/runs/$run/pending_deployments" --jq '.[0].environment.id')
gh api -X POST "repos/{owner}/{repo}/actions/runs/$run/pending_deployments" \
  -F "environment_ids[]=$env_id" -f state=approved -f comment="Approved by the owner"
```
