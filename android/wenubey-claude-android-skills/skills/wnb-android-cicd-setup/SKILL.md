---
name: wnb-android-cicd-setup
description: Set up end-to-end CI/CD for an Android app on GitHub Actions and Google Play — lint, unit tests and emulator UI tests on every push and PR, then tag-driven releases that build a signed bundle, upload it to Play's internal track and promote it to production after approval, with the store listing kept as code. Use when a project has no CI or release pipeline yet, when the user asks to automate Play Store releases, or before using the wnb-android-release skill in a new repo.
---

# Android CI/CD setup

Installs the pipeline that `wnb-android-release`, `wnb-ci-doctor` and `wnb-play-policy-check` expect.
Templates are in `templates/` next to this file: `ci.yml`, `release.yml`, `gradle-snippets.md`.

Several steps happen in the user's Google accounts or create things on GitHub — do those only
with the user's go-ahead, and never put a secret value in chat, a commit or a log.

## 0. Check the starting point

- Android app module (usually `app`), Gradle Kotlin DSL with a version catalog, AGP version
  (`gradle/libs.versions.toml`): GPP 3.x for AGP 8, GPP 4.x only with AGP 9.
- A GitHub remote (`gh repo view`) and `gh auth status` with the `workflow` scope (needed to push
  workflow files).
- **The app must already exist in Play Console with one bundle uploaded by hand** — the Play API
  cannot create an app. If it does not, help the user do the first manual upload and stop here.
- A release upload key (`keytool -genkeypair … -alias upload`) kept outside the repo, ideally under
  `~/keystores/`, with a gitignored `keystore.properties` pointing at it.

## 1. Gradle

Apply everything in `templates/gradle-snippets.md`: Gradle Play Publisher, signing from
`keystore.properties`, versions from tags, R8 + resource shrinking, a Gradle Managed Device, the
`play { }` block, and the `.gitignore` lines. Then verify:

```bash
./gradlew :<module>:assembleRelease -PversionName=1.2.3
aapt2 dump badging <module>/build/outputs/apk/release/*.apk | head -1   # versionCode='10203' versionName='1.2.3'
./gradlew tasks --all | grep pixel6Api34DebugAndroidTest
./gradlew :<module>:lintDebug :<module>:testDebugUnitTest                # fix anything red before CI does
```

## 2. CI workflow

Copy `templates/ci.yml` to `.github/workflows/ci.yml`. Replace `app/` paths if the module has
another name. Commit, push, and watch the first run (`gh run watch`); it must be green before going
further. Add the badge to the README:
`[![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<owner>/<repo>/actions/workflows/ci.yml)`.

## 3. Play service account (the user does this; guide them step by step)

1. Google Cloud console → new project (e.g. `<app>-ci`).
2. APIs & Services → Library → enable **Google Play Android Developer API**.
3. IAM & Admin → Service accounts → create `play-publisher` (no roles) → Keys → Add key → JSON.
   The file is a password: move it to `~/keystores/` and `chmod 600` it. If it lands inside the repo,
   move it out immediately and confirm with `git status` that it was never committed.
4. Play Console → Users and permissions → Invite new users → the service account's e-mail →
   App permissions → this app → *Release apps to testing tracks*, *Release to production, exclude
   devices, and use Play App Signing*, *Manage store presence* → Invite.

Verify access without uploading anything (read-only):

```bash
ANDROID_PUBLISHER_CREDENTIALS="$(cat ~/keystores/<key>.json)" \
  ./gradlew :<module>:bootstrapListing --app-details --listings --release-notes
```

This also pulls the current store listing into `<module>/src/main/play/` — commit it; from now on
the listing lives in the repo. Avoid `--products`: the legacy in-app products endpoint answers
"403 Please migrate to the new publishing API". Rename `release-notes/<lang>/production.txt` to
`default.txt`.

## 4. Secrets and the production gate (with the user's go-ahead)

Set secrets straight from files so values never appear in chat or logs:

```bash
gh secret set PLAY_SERVICE_ACCOUNT_JSON < ~/keystores/<key>.json
base64 -i ~/keystores/<upload>.jks | tr -d '\n' | gh secret set UPLOAD_KEYSTORE_BASE64
grep '^storePassword=' keystore.properties | cut -d= -f2- | tr -d '\n' | gh secret set UPLOAD_STORE_PASSWORD
grep '^keyPassword='   keystore.properties | cut -d= -f2- | tr -d '\n' | gh secret set UPLOAD_KEY_PASSWORD
```

Create the `production` environment with the owner as required reviewer, deployable only from
version tags:

```bash
uid=$(gh api user --jq .id)
echo "{\"reviewers\":[{\"type\":\"User\",\"id\":$uid}],\"deployment_branch_policy\":{\"protected_branches\":false,\"custom_branch_policies\":true}}" \
  | gh api -X PUT repos/{owner}/{repo}/environments/production --input -
gh api -X POST repos/{owner}/{repo}/environments/production/deployment-branch-policies -f name='v*' -f type=tag
```

## 5. Release workflow

Copy `templates/release.yml` to `.github/workflows/release.yml` (adjust `app/` paths). It runs on
`v1.2.3` tags: unit tests → signed bundle (+ R8 mapping) to the internal track → GitHub release →
waits for approval → promotes the same bundle to production. Release notes are the tag message.

## 6. Project settings and first release

Write `.claude/android-tooling.json` (see `config/android-tooling.example.json` in claude-android-skills)
with the module, application id, workflow/job names, environment, secrets and listing directory,
so the other skills and agents need no guessing. Then do the first release with the
`wnb-android-release` skill (a patch version is fine) and confirm the log line
`Updating [completed] release (<applicationId>:[<versionCode>]) in track 'internal'`.
