# CI — GitHub Actions release job

Builds a signed `.ipa` on `macos-latest` from a base64 `.p12` and provisioning profiles held in
secrets, verifies it, and uploads it as an artifact. **It does not upload to App Store Connect** —
that is the `app-store-publish` skill, as a separate job.

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]`
search-result excerpt only, `[unverified]` model knowledge. The `security` sequence is `[verified]`
from fastlane's source; the workflow as a whole is `[unverified]` — it was never executed, because
there is no macOS runner in the authoring environment. Treat the first run as the real test.

## 1. Secrets

Create them under Settings → Secrets and variables → Actions, ideally scoped to an **environment**
with required reviewers rather than as plain repository secrets. Repository secrets are readable by
any workflow in the repo, including one added in a pull request.

| Secret | Value |
|---|---|
| `DIST_CERT_P12_BASE64` | Apple Distribution certificate + private key, exported as `.p12`, base64 with no line wrapping (`ci-keychain.md` §5) |
| `DIST_CERT_P12_PASSWORD` | The `.p12` export password |
| `PROVISIONING_PROFILE_BASE64` | The App Store `.mobileprovision`, base64 no wrapping. One secret per embedded target if you have extensions |
| `APPLE_TEAM_ID` | 10-character Team ID, e.g. `ABCDE12345` |
| `ASC_KEY_ID` | App Store Connect API key ID |
| `ASC_ISSUER_ID` | App Store Connect issuer ID (UUID) |
| `ASC_KEY_P8_BASE64` | The `.p8`, base64 no wrapping (`asc-api-key.md` §4) |

Encoding, on the machine that holds the files:

```bash
# Linux
base64 -w0 cert.p12 && base64 -w0 app.mobileprovision && base64 -w0 AuthKey_ABC1234567.p8
# macOS (no -w flag)
base64 -i cert.p12 | tr -d '\n'
```

Delete any `.b64` intermediates you wrote to disk. They are the private keys in another coat.

Using `fastlane match` instead? Replace the certificate and profile secrets with `MATCH_PASSWORD`
plus git or S3 credentials, and replace steps 3 and 4 below with `fastlane match appstore
--readonly`. See `match.md`.

## 2. The workflow

`.github/workflows/release-ipa.yml`:

```yaml
name: Release IPA

on:
  workflow_dispatch:
    inputs:
      marketing_version:
        description: 'Marketing version, e.g. 3.8.0'
        required: true
  push:
    tags:
      - 'v*'

permissions:
  contents: read

concurrency:
  group: release-ipa-${{ github.ref }}
  cancel-in-progress: false

jobs:
  build:
    name: Archive and export signed .ipa
    runs-on: macos-latest
    environment: ios-release        # gate the signing secrets behind required reviewers
    timeout-minutes: 60

    env:
      WORKSPACE: MyApp.xcworkspace
      SCHEME: MyApp
      CONFIGURATION: Release
      BUNDLE_ID: com.example.myapp
      XCODE_APP: /Applications/Xcode_16.4.app
      # fastlane and other Ruby tooling break on a non-UTF-8 locale.
      LANG: en_US.UTF-8
      LC_ALL: en_US.UTF-8

    steps:
      - uses: actions/checkout@v4

      # ---------------------------------------------------------------- host
      - name: Select and report Xcode
        run: |
          set -euo pipefail
          ls /Applications | grep -i '^Xcode' || true
          sudo xcode-select -s "$XCODE_APP"
          xcodebuild -version
          # The accepted ExportOptions `method` values depend on THIS Xcode. Read them.
          xcodebuild -help | grep -A6 -i 'method' || true

      # ------------------------------------------------------------- keychain
      - name: Create keychain and import distribution certificate
        env:
          DIST_CERT_P12_BASE64: ${{ secrets.DIST_CERT_P12_BASE64 }}
          DIST_CERT_P12_PASSWORD: ${{ secrets.DIST_CERT_P12_PASSWORD }}
        run: |
          set -euo pipefail
          KEYCHAIN="$RUNNER_TEMP/build.keychain-db"
          KEYCHAIN_PASSWORD="$(uuidgen)"
          echo "KEYCHAIN=$KEYCHAIN" >> "$GITHUB_ENV"
          echo "::add-mask::$KEYCHAIN_PASSWORD"
          echo "KEYCHAIN_PASSWORD=$KEYCHAIN_PASSWORD" >> "$GITHUB_ENV"

          security create-keychain -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN"
          security default-keychain -s "$KEYCHAIN"
          security unlock-keychain -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN"
          # 6h idle timeout — the default is far shorter than a cold archive.
          security set-keychain-settings -lut 21600 "$KEYCHAIN"
          # Prepend, do NOT replace: the user keychains hold Apple's intermediates.
          security list-keychains -s "$KEYCHAIN" $(security list-keychains -d user | tr -d '"')

          printf '%s' "$DIST_CERT_P12_BASE64" | base64 --decode > "$RUNNER_TEMP/dist.p12"
          security import "$RUNNER_TEMP/dist.p12" \
            -k "$KEYCHAIN" \
            -P "$DIST_CERT_P12_PASSWORD" \
            -T /usr/bin/codesign \
            -T /usr/bin/security \
            -T /usr/bin/productbuild \
            -T /usr/bin/productsign
          rm -f "$RUNNER_TEMP/dist.p12"

          # Without this, codesign blocks on an invisible GUI prompt or fails
          # with errSecInternalComponent.
          security set-key-partition-list \
            -S apple-tool:,apple:,codesign: -s -k "$KEYCHAIN_PASSWORD" "$KEYCHAIN"

          echo "Signing identities available:"
          security find-identity -v -p codesigning "$KEYCHAIN"

      # -------------------------------------------------------------- profile
      - name: Install provisioning profile
        env:
          PROVISIONING_PROFILE_BASE64: ${{ secrets.PROVISIONING_PROFILE_BASE64 }}
        run: |
          set -euo pipefail
          PROFILE_DIR="$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles"
          LEGACY_DIR="$HOME/Library/MobileDevice/Provisioning Profiles"
          mkdir -p "$PROFILE_DIR" "$LEGACY_DIR"

          printf '%s' "$PROVISIONING_PROFILE_BASE64" | base64 --decode \
            > "$RUNNER_TEMP/app.mobileprovision"

          UUID="$(security cms -D -i "$RUNNER_TEMP/app.mobileprovision" | plutil -extract UUID raw -)"
          NAME="$(security cms -D -i "$RUNNER_TEMP/app.mobileprovision" | plutil -extract Name raw -)"
          EXPIRY="$(security cms -D -i "$RUNNER_TEMP/app.mobileprovision" | plutil -extract ExpirationDate raw -)"
          echo "Profile: $NAME ($UUID) expires $EXPIRY"
          echo "PROFILE_NAME=$NAME" >> "$GITHUB_ENV"

          # Write to both locations: Xcode 16+ reads the first, older Xcode the second.
          cp "$RUNNER_TEMP/app.mobileprovision" "$PROFILE_DIR/$UUID.mobileprovision"
          cp "$RUNNER_TEMP/app.mobileprovision" "$LEGACY_DIR/$UUID.mobileprovision"

      # ---------------------------------------------------------------- ASC key
      - name: Write App Store Connect API key
        env:
          ASC_KEY_P8_BASE64: ${{ secrets.ASC_KEY_P8_BASE64 }}
          ASC_KEY_ID: ${{ secrets.ASC_KEY_ID }}
        run: |
          set -euo pipefail
          mkdir -p "$RUNNER_TEMP/private_keys"
          printf '%s' "$ASC_KEY_P8_BASE64" | base64 --decode \
            > "$RUNNER_TEMP/private_keys/AuthKey_${ASC_KEY_ID}.p8"
          chmod 600 "$RUNNER_TEMP/private_keys/AuthKey_${ASC_KEY_ID}.p8"

      # -------------------------------------------------------------- versions
      - name: Compute build number
        run: |
          set -euo pipefail
          # github.run_number is monotonic per workflow file and never collides.
          echo "BUILD_NUMBER=${{ github.run_number }}" >> "$GITHUB_ENV"
          echo "MARKETING_VERSION=${{ inputs.marketing_version || '0.0.0' }}" >> "$GITHUB_ENV"

      # -------------------------------------------------------------- packages
      - name: Resolve Swift packages
        run: |
          set -euo pipefail
          xcodebuild -resolvePackageDependencies \
            -workspace "$WORKSPACE" -scheme "$SCHEME" \
            -clonedSourcePackagesDirPath "$PWD/.spm-cache"

      # --------------------------------------------------------------- archive
      - name: Archive
        run: |
          set -euo pipefail
          mkdir -p build
          set -o pipefail
          NSUnbufferedIO=YES xcodebuild \
            -workspace "$WORKSPACE" \
            -scheme "$SCHEME" \
            -configuration "$CONFIGURATION" \
            -destination 'generic/platform=iOS' \
            -archivePath "$PWD/build/App.xcarchive" \
            -resultBundlePath "$PWD/build/result.xcresult" \
            -clonedSourcePackagesDirPath "$PWD/.spm-cache" \
            CODE_SIGN_STYLE=Manual \
            DEVELOPMENT_TEAM="${{ secrets.APPLE_TEAM_ID }}" \
            CODE_SIGN_IDENTITY="Apple Distribution" \
            PROVISIONING_PROFILE_SPECIFIER="$PROFILE_NAME" \
            MARKETING_VERSION="$MARKETING_VERSION" \
            CURRENT_PROJECT_VERSION="$BUILD_NUMBER" \
            archive 2>&1 | tee build/archive.log | xcbeautify

          /usr/libexec/PlistBuddy -c 'Print :ApplicationProperties' build/App.xcarchive/Info.plist

      # ---------------------------------------------------------------- export
      - name: Write ExportOptions.plist
        run: |
          set -euo pipefail
          cat > build/ExportOptions.plist <<PLIST
          <?xml version="1.0" encoding="UTF-8"?>
          <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
          <plist version="1.0">
          <dict>
              <key>method</key><string>app-store-connect</string>
              <key>destination</key><string>export</string>
              <key>teamID</key><string>${{ secrets.APPLE_TEAM_ID }}</string>
              <key>signingStyle</key><string>manual</string>
              <key>signingCertificate</key><string>Apple Distribution</string>
              <key>provisioningProfiles</key>
              <dict>
                  <key>${BUNDLE_ID}</key><string>${PROFILE_NAME}</string>
              </dict>
              <key>uploadSymbols</key><true/>
              <key>stripSwiftSymbols</key><true/>
              <key>manageAppVersionAndBuildNumber</key><false/>
          </dict>
          </plist>
          PLIST
          plutil -lint build/ExportOptions.plist

      - name: Export .ipa
        env:
          ASC_KEY_ID: ${{ secrets.ASC_KEY_ID }}
          ASC_ISSUER_ID: ${{ secrets.ASC_ISSUER_ID }}
        run: |
          set -euo pipefail
          set -o pipefail
          NSUnbufferedIO=YES xcodebuild -exportArchive \
            -archivePath "$PWD/build/App.xcarchive" \
            -exportPath  "$PWD/build/export" \
            -exportOptionsPlist "$PWD/build/ExportOptions.plist" \
            -allowProvisioningUpdates \
            -authenticationKeyPath "$RUNNER_TEMP/private_keys/AuthKey_${ASC_KEY_ID}.p8" \
            -authenticationKeyID "$ASC_KEY_ID" \
            -authenticationKeyIssuerID "$ASC_ISSUER_ID" \
            2>&1 | tee build/export.log | xcbeautify

          plutil -p build/export/DistributionSummary.plist

      # ----------------------------------------------------------------- verify
      - name: Verify the signed .ipa
        run: |
          set -euo pipefail
          IPA="$(ls build/export/*.ipa)"
          WORK="$RUNNER_TEMP/verify"; rm -rf "$WORK"; mkdir -p "$WORK"
          unzip -q "$IPA" -d "$WORK"
          APP="$(echo "$WORK"/Payload/*.app)"

          codesign -dv --verbose=4 "$APP" 2>&1 \
            | grep -E 'Identifier=|Authority=|TeamIdentifier=|flags='
          codesign --verify --deep --strict --verbose=2 "$APP"

          codesign -dv "$APP" 2>&1 | grep -q 'Authority=Apple Distribution' \
            || { echo "FAIL: not signed with an Apple Distribution certificate"; exit 1; }

          security cms -D -i "$APP/embedded.mobileprovision" > "$WORK/p.plist"
          plutil -extract Name           raw -o - "$WORK/p.plist"
          plutil -extract ExpirationDate raw -o - "$WORK/p.plist"
          if plutil -extract ProvisionedDevices raw -o - "$WORK/p.plist" >/dev/null 2>&1; then
            echo "FAIL: profile carries a device list — not an App Store profile"; exit 1
          fi

          /usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier'         "$APP/Info.plist"
          /usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$APP/Info.plist"
          /usr/libexec/PlistBuddy -c 'Print :CFBundleVersion'            "$APP/Info.plist"

      # --------------------------------------------------------------- artifacts
      - name: Upload .ipa
        uses: actions/upload-artifact@v4
        with:
          name: MyApp-${{ env.MARKETING_VERSION }}-${{ env.BUILD_NUMBER }}-ipa
          path: build/export/*.ipa
          if-no-files-found: error
          retention-days: 30

      - name: Upload dSYMs
        uses: actions/upload-artifact@v4
        with:
          # dSYMs are NOT in the .ipa. Lose them and this build's crash reports
          # can never be symbolicated.
          name: MyApp-${{ env.MARKETING_VERSION }}-${{ env.BUILD_NUMBER }}-dsyms
          path: build/App.xcarchive/dSYMs
          if-no-files-found: error
          retention-days: 90

      - name: Upload build logs
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: build-logs-${{ github.run_number }}
          path: |
            build/archive.log
            build/export.log
            build/export/Packaging.log
            build/export/DistributionSummary.plist
          if-no-files-found: warn
          retention-days: 14

      # ----------------------------------------------------------------- cleanup
      - name: Clean up signing material
        if: always()
        run: |
          security delete-keychain "$KEYCHAIN" 2>/dev/null || true
          rm -rf "$RUNNER_TEMP/private_keys"
          rm -f  "$RUNNER_TEMP"/*.p12 "$RUNNER_TEMP"/*.mobileprovision
          rm -f  "$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles/"*.mobileprovision \
                 "$HOME/Library/MobileDevice/Provisioning Profiles/"*.mobileprovision 2>/dev/null || true
```

## 3. Notes on the workflow

- **`if-no-files-found: error`** on the `.ipa` and dSYM uploads. Without it, a renamed output path
  produces a green build with an empty artifact, discovered days later.
- **`set -o pipefail`** wherever xcodebuild is piped to `xcbeautify`. Without it every failed build
  reports the formatter's exit status and looks green.
- **The verify step exits non-zero on a bad identity or a device-list profile.** A CI job that
  builds an unusable `.ipa` and passes is worse than one that fails.
- **Cleanup runs `if: always()`.** GitHub-hosted runners are destroyed anyway; on a self-hosted
  runner this is the difference between a shared machine and a shared distribution certificate.
- `concurrency` with `cancel-in-progress: false` — cancelling a release build mid-archive leaves a
  keychain and an installed profile behind.
- **Pin the Xcode version.** `macos-latest` rotates its default Xcode without notice, and a rotation
  changes both the SDK and the accepted `method` values. The `xcodebuild -help | grep method` line
  in the first step exists so that a rotation shows up in the log rather than as a mystery.

## 4. With fastlane instead

If the repo already has a Fastfile, replace steps 3–8 with:

```yaml
      - uses: ruby/setup-ruby@v1
        with:
          bundler-cache: true

      - name: Build
        env:
          MATCH_PASSWORD: ${{ secrets.MATCH_PASSWORD }}
          MATCH_GIT_PRIVATE_KEY: ${{ secrets.MATCH_GIT_PRIVATE_KEY }}
          APP_STORE_CONNECT_API_KEY_KEY_ID: ${{ secrets.ASC_KEY_ID }}
          APP_STORE_CONNECT_API_KEY_ISSUER_ID: ${{ secrets.ASC_ISSUER_ID }}
          APP_STORE_CONNECT_API_KEY_KEY: ${{ secrets.ASC_KEY_P8_BASE64 }}
          APP_STORE_CONNECT_API_KEY_IS_KEY_CONTENT_BASE64: 'true'
        run: bundle exec fastlane archive_appstore
```

Those environment variable names are `[verified]` from fastlane's source — see `asc-api-key.md` §5.
`setup_ci` in the lane's `before_all` replaces the whole keychain step (`ci-keychain.md` §4).

## 5. Handing off to upload

This job stops at a verified `.ipa` artifact. Add a second job that downloads it and uploads to App
Store Connect using the `app-store-publish` skill. Keeping them separate means a signing failure and
an upload failure are distinguishable, and an `.ipa` can be re-uploaded without rebuilding.
