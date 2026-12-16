# CI with GitHub Actions

`r0adkll/upload-google-play` is the lowest-effort CI path: one step, no Ruby, no bespoke script.
The input table and the example below are verbatim from the action's README (read 2026-08-05).

## Inputs

| Input | Default | Required |
|---|---|---|
| `releaseFiles` | — | yes |
| `serviceAccountJsonPlainText` | — | yes (or `serviceAccountJson`) |
| `serviceAccountJson` | — | yes (or `serviceAccountJsonPlainText`) |
| `packageName` | — | yes |
| `tracks` | `production` | yes |
| `releaseName` | Play Console default | no |
| `inAppUpdatePriority` | `0` | no |
| `userFraction` | — | no |
| `status` | `completed` | no |
| `whatsNewDirectory` | — | no |
| `mappingFile` | — | no |
| `debugSymbols` | — | no |
| `changesNotSentForReview` | `false` | no |
| `existingEditId` | — | no |
| `versionCodesToRetain` | — | no |

Note `tracks` defaults to `production`. Set it on every use.

The README's own snippet writes `serviceAccountJsonPlainText: ${{ SERVICE_ACCOUNT_JSON }}`,
which is missing the `secrets.` prefix and will resolve to nothing. Always write
`${{ secrets.SERVICE_ACCOUNT_JSON }}`.

`whatsNewDirectory` expects files named `whatsnew-<locale>` (e.g. `whatsnew-en-US`) —
`[unverified]`, the README did not specify. This is **a different layout from supply's**
`changelogs/<versionCode>.txt`. If a repo uses both fastlane and this action, the changelogs
live in two places and will drift.

## Required secrets

| Secret | Contents |
|---|---|
| `SERVICE_ACCOUNT_JSON` | The whole service-account JSON key, pasted raw |
| `UPLOAD_KEYSTORE_BASE64` | `base64 -w0 upload-keystore.jks` |
| `UPLOAD_KEYSTORE_PASSWORD` | Keystore password |
| `UPLOAD_KEY_ALIAS` | Upload key alias |
| `UPLOAD_KEY_PASSWORD` | Key password |

Produce the keystore secret with:

```bash
base64 -w0 upload-keystore.jks > keystore.b64   # macOS: base64 -i upload-keystore.jks -o keystore.b64
```

Paste the contents into the repository secret, then delete the local `keystore.b64`.

## Complete workflow

`.github/workflows/play-release.yml`:

```yaml
name: Play release

on:
  push:
    tags:
      - "v*"
  workflow_dispatch:
    inputs:
      track:
        description: Play track
        type: choice
        default: internal
        options: [internal, alpha, beta, production]
      status:
        description: Release status
        type: choice
        default: completed
        options: [draft, inProgress, completed]
      userFraction:
        description: Staged rollout fraction, e.g. 0.1 (required when status is inProgress)
        type: string
        default: ""

permissions:
  contents: read

concurrency:
  group: play-release-${{ github.ref }}
  cancel-in-progress: false

jobs:
  publish:
    runs-on: ubuntu-latest
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - uses: gradle/actions/setup-gradle@v4

      - name: Restore the upload keystore
        env:
          UPLOAD_KEYSTORE_BASE64: ${{ secrets.UPLOAD_KEYSTORE_BASE64 }}
        run: |
          echo "$UPLOAD_KEYSTORE_BASE64" | base64 -d > "$RUNNER_TEMP/upload-keystore.jks"

      - name: Build the release bundle
        env:
          UPLOAD_KEYSTORE_PATH: ${{ runner.temp }}/upload-keystore.jks
          UPLOAD_KEYSTORE_PASSWORD: ${{ secrets.UPLOAD_KEYSTORE_PASSWORD }}
          UPLOAD_KEY_ALIAS: ${{ secrets.UPLOAD_KEY_ALIAS }}
          UPLOAD_KEY_PASSWORD: ${{ secrets.UPLOAD_KEY_PASSWORD }}
        run: |
          ./gradlew bundleRelease \
            -Pandroid.injected.signing.store.file="$UPLOAD_KEYSTORE_PATH" \
            -Pandroid.injected.signing.store.password="$UPLOAD_KEYSTORE_PASSWORD" \
            -Pandroid.injected.signing.key.alias="$UPLOAD_KEY_ALIAS" \
            -Pandroid.injected.signing.key.password="$UPLOAD_KEY_PASSWORD"

      - name: Collect native debug symbols
        run: |
          SYMS=app/build/intermediates/merged_native_libs/release/out/lib
          if [ -d "$SYMS" ]; then
            (cd "$SYMS" && zip -qr "$RUNNER_TEMP/native-debug-symbols.zip" .)
            echo "NATIVE_SYMBOLS=$RUNNER_TEMP/native-debug-symbols.zip" >> "$GITHUB_ENV"
          else
            echo "no native libs; skipping"
          fi

      - name: Upload to Google Play
        uses: r0adkll/upload-google-play@v1
        with:
          serviceAccountJsonPlainText: ${{ secrets.SERVICE_ACCOUNT_JSON }}
          packageName: com.example.app
          releaseFiles: app/build/outputs/bundle/release/app-release.aab
          tracks: ${{ inputs.track || 'internal' }}
          status: ${{ inputs.status || 'completed' }}
          userFraction: ${{ inputs.userFraction }}
          releaseName: ${{ github.ref_name }}
          inAppUpdatePriority: 0
          whatsNewDirectory: distribution/whatsnew
          mappingFile: app/build/outputs/mapping/release/mapping.txt
          debugSymbols: ${{ env.NATIVE_SYMBOLS }}
          changesNotSentForReview: false

      - name: Archive the bundle and mapping
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: release-artifacts
          retention-days: 30
          path: |
            app/build/outputs/bundle/release/app-release.aab
            app/build/outputs/mapping/release/mapping.txt
```

`distribution/whatsnew/` looks like:

```
distribution/
└── whatsnew/
    ├── whatsnew-en-US
    ├── whatsnew-de-DE
    └── whatsnew-fr-FR
```

## Promotion workflow

Promotion needs no build. `releaseFiles` is required by the action, so promote with the
Publishing API script instead — it is a two-call operation:

`.github/workflows/play-promote.yml`:

```yaml
name: Promote Play release

on:
  workflow_dispatch:
    inputs:
      versionCode:
        description: versionCode to promote
        required: true
        type: string
      track:
        type: choice
        default: production
        options: [alpha, beta, production]
      userFraction:
        description: e.g. 0.1 — leave blank to go straight to 100%
        type: string
        default: ""

permissions:
  contents: read

jobs:
  promote:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install google-auth requests
      - name: Promote
        env:
          SERVICE_ACCOUNT_JSON: ${{ secrets.SERVICE_ACCOUNT_JSON }}
        run: |
          ARGS=(promote
            --package com.example.app
            --version-code "${{ inputs.versionCode }}"
            --track "${{ inputs.track }}"
            --retain-existing)
          if [ -n "${{ inputs.userFraction }}" ]; then
            ARGS+=(--status inProgress --user-fraction "${{ inputs.userFraction }}")
          else
            ARGS+=(--status completed)
          fi
          python3 .claude/skills/play-store-publish/references/upload_aab.py "${ARGS[@]}"
```

The script reads `SERVICE_ACCOUNT_JSON` from the environment, so the key never touches disk.

## fastlane in CI

If the repo already uses fastlane, replace the upload step with:

```yaml
      - uses: ruby/setup-ruby@v1
        with:
          bundler-cache: true

      - name: Upload to Google Play
        env:
          SUPPLY_JSON_KEY_DATA: ${{ secrets.SERVICE_ACCOUNT_JSON }}
          UPLOAD_KEYSTORE_PATH: ${{ runner.temp }}/upload-keystore.jks
          UPLOAD_KEYSTORE_PASSWORD: ${{ secrets.UPLOAD_KEYSTORE_PASSWORD }}
          UPLOAD_KEY_ALIAS: ${{ secrets.UPLOAD_KEY_ALIAS }}
          UPLOAD_KEY_PASSWORD: ${{ secrets.UPLOAD_KEY_PASSWORD }}
        run: bundle exec fastlane android internal
```

`SUPPLY_JSON_KEY_DATA` takes the JSON body directly — preferred in CI over `SUPPLY_JSON_KEY`,
which needs a file on disk.

## CI hygiene

- Never `echo` a secret, and never `cat` the service-account JSON while debugging a failure.
- Use `concurrency` with `cancel-in-progress: false`. Two overlapping runs create two edits
  against the same app and the second commit fails.
- Keep the mapping file as a build artifact even when the upload step fails — regenerating it
  later from a different build will not match the shipped binary.
- Gate production on `workflow_dispatch` rather than a tag push. A staged rollout should be a
  deliberate human action.
