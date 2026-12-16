# CI — GitHub Actions release job

Builds a signed AAB from a base64 keystore held in a secret and uploads the artifact. It does not
publish to Play; that is a separate job with a service account.

## 1. Create the secrets

Encode the keystore. **Encode with no line wrapping** — a wrapped blob decodes to a corrupt file and
fails as `Keystore was tampered with, or password was incorrect`.

```bash
# Linux
base64 -w0 ~/.android-keystores/myapp-upload.jks > upload.jks.b64

# macOS (no -w flag)
base64 -i ~/.android-keystores/myapp-upload.jks | tr -d '\n' > upload.jks.b64
```

Add four repository secrets (Settings → Secrets and variables → Actions):

| Secret | Value |
|---|---|
| `UPLOAD_KEYSTORE_BASE64` | contents of `upload.jks.b64` |
| `UPLOAD_KEYSTORE_PASSWORD` | store password |
| `UPLOAD_KEY_ALIAS` | e.g. `upload` |
| `UPLOAD_KEY_PASSWORD` | key password |

Then delete the local `.b64` file — it is the keystore in another coat.

```bash
rm -f upload.jks.b64
```

Repository secrets are readable by any workflow in the repo, including one added by a PR from a
maintainer. For a keystore that matters, use an **environment** with required reviewers (as below)
rather than plain repository secrets.

## 2. The workflow

`.github/workflows/release-aab.yml`:

```yaml
name: Release AAB

on:
  workflow_dispatch:
  push:
    tags:
      - 'v*'

permissions:
  contents: read

jobs:
  build:
    name: Build signed AAB
    runs-on: ubuntu-latest
    # Gate the signing secrets behind an environment with required reviewers.
    environment: release
    timeout-minutes: 45

    steps:
      - name: Check out
        uses: actions/checkout@v4
        with:
          # Full history: the versionCode fallback counts commits.
          fetch-depth: 0

      - name: Set up JDK
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
          cache: gradle

      - name: Make the wrapper executable
        run: chmod +x ./gradlew

      - name: Decode upload keystore
        env:
          UPLOAD_KEYSTORE_BASE64: ${{ secrets.UPLOAD_KEYSTORE_BASE64 }}
        run: |
          set -euo pipefail
          printf '%s' "$UPLOAD_KEYSTORE_BASE64" | base64 --decode > "$RUNNER_TEMP/upload.jks"
          # Fail loudly now rather than three minutes into the build.
          test -s "$RUNNER_TEMP/upload.jks"
          keytool -list -keystore "$RUNNER_TEMP/upload.jks" \
            -storepass "${{ secrets.UPLOAD_KEYSTORE_PASSWORD }}" > /dev/null

      - name: Build release bundle
        env:
          ANDROID_KEYSTORE_PATH: ${{ runner.temp }}/upload.jks
          ANDROID_KEYSTORE_PASSWORD: ${{ secrets.UPLOAD_KEYSTORE_PASSWORD }}
          ANDROID_KEY_ALIAS: ${{ secrets.UPLOAD_KEY_ALIAS }}
          ANDROID_KEY_PASSWORD: ${{ secrets.UPLOAD_KEY_PASSWORD }}
          # Consumed by the versionCode function in app/build.gradle.kts.
          ORG_GRADLE_PROJECT_versionCode: ${{ github.run_number }}
        run: ./gradlew --no-daemon --stacktrace clean bundleRelease

      - name: Verify the signature
        run: |
          set -euo pipefail
          AAB=$(find app/build/outputs/bundle -name '*.aab' -print -quit)
          echo "Artifact: $AAB"
          ls -lh "$AAB"
          keytool -printcert -jarfile "$AAB"
          # An artifact signed with the debug key must never leave the runner.
          if keytool -printcert -jarfile "$AAB" | grep -q 'CN=Android Debug'; then
            echo "::error::AAB is signed with the debug key"
            exit 1
          fi

      - name: Upload artifacts
        uses: actions/upload-artifact@v4
        with:
          name: release-aab-${{ github.run_number }}
          path: |
            app/build/outputs/bundle/release/*.aab
            app/build/outputs/mapping/release/mapping.txt
            app/build/outputs/native-debug-symbols/release/*.zip
          if-no-files-found: error
          retention-days: 30

      - name: Remove the keystore
        if: always()
        run: rm -f "$RUNNER_TEMP/upload.jks"
```

## Why each piece is there

| Step / setting | Reason |
|---|---|
| `permissions: contents: read` | The default token is broader than this job needs. |
| `environment: release` | Puts the signing secrets behind a reviewable gate; without it any workflow run can read them. |
| `fetch-depth: 0` | A shallow clone makes `git rev-list --count HEAD` return 1, so the versionCode fallback silently produces `1`. |
| `java-version: '17'` | AGP 8.x requires JDK 17. Check the AGP version in `gradle/libs.versions.toml` against the AGP release notes and raise this if the project is on a newer AGP. |
| `chmod +x ./gradlew` | The exec bit is often missing in repos authored on Windows. |
| `printf '%s'` not `echo` | `echo` can append a newline that corrupts the decode on some shells. |
| `keytool -list` after decoding | Distinguishes "bad base64" from "bad password" from "bad build" while there is still one obvious cause. |
| `ORG_GRADLE_PROJECT_versionCode` | Sets the Gradle property `versionCode` without putting it on the command line. See `versioning.md`. |
| Mapping file in the artifact | Crash reports from this build are unreadable without it, and it cannot be regenerated later. |
| `if-no-files-found: error` | Otherwise a renamed output path produces a green run with an empty artifact. |
| `rm -f` with `if: always()` | The runner is ephemeral, but a self-hosted runner is not. |

## Do not

- Commit the keystore or the `.b64` blob, even to a private repo.
- `echo` a secret, or pass one via `-P` on the Gradle command line — `-P` values are visible in the
  process table, and CI log masking only covers exact secret values.
- Run this workflow on `pull_request` from forks. Fork PRs cannot read secrets, so the job fails
  confusingly; and if it could, an untrusted PR would have your signing key.
- Use `actions/upload-artifact` for anything containing credentials. The AAB and mapping file are
  safe; the keystore is not.

## Publishing from CI

Uploading to Play is a separate concern and needs a Google Play service account JSON, not the
keystore. Two established paths:

- `r0adkll/upload-google-play@v1` — takes `serviceAccountJsonPlainText`, `packageName`,
  `releaseFiles`, `tracks`, `mappingFile`, `debugSymbols`, `status`, `userFraction`.
- `fastlane supply` / `upload_to_play_store` — reads `SUPPLY_JSON_KEY_DATA` from the environment.

Add the upload as a **separate job** that depends on this one and downloads its artifact, so a
publishing failure never forces a rebuild and a build failure never half-publishes.
