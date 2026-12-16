# archive-upload

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Archive and upload

When building from Xcode sources, dry run first.

```bash
<skill-dir>/scripts/xcode-upload.sh archive \
  --source-root /absolute/path/to/repository \
  --workspace /absolute/path/to/repository/App.xcworkspace \
  --scheme App --archive-path /absolute/path/App.xcarchive \
  --bundle-id com.example.app \
  --platform IOS --marketing-version 1.2.0 --build-number 42 \
  --team-id ABCDE12345 --distribution-scope APP_STORE \
  --expected-xcode-build 17F113 --expected-sdk-version 26.5 \
  --developer-dir /Applications/Xcode.app/Contents/Developer
```

After archive-creation approval, or after the archive dry run qualifies under bounded
automation, execute, then dry run `xcode-upload.sh upload ...` separately using the
archive digest that was printed. The archive hashes the whole
`--source-root` except `.git` and builds from a temporary copy that allows only safe
relative symlinks. It rejects `*.p8` / `*.pem` / `*.p12` inside the source root and an ASC
key path pointing inside it. The archive `xcodebuild` runs with `ASC_KEY_ID`,
`ASC_ISSUER_ID`, and `ASC_PRIVATE_KEY_PATH` removed from the environment, and
`sandbox-exec` explicitly denies file reads of the standard key directory and any custom
key path. This is not a general build sandbox: network, Keychain, other files, and the
rest of the caller environment remain allowed. Archive creation does not pass
`-allowProvisioningUpdates`, so it makes no intended Developer Portal changes. Package
versions are pinned through `Package.resolved`, but project tooling may still use the
network. Replace build phases that depend on `.git` with pre-generated values. Because a
source hash cannot prove that an arbitrary build script did not read outside the root, the
caller environment, or the network, explain that the later archive digest is the boundary
that pins the actual output bytes.

Pass upload the same scope, exact Xcode build, `--expected-sdk-version`, developer
directory, and a `--provenance-output` outside the repository. Because Xcode may create or
update provisioning assets, include `--allow-provisioning-updates` in the plan. By
default, take an explicit `--confirm-provisioning-updates ALLOW_PROVISIONING_UPDATES`
approval separate from the scoped upload approval. Bounded automation may supply it from
the same up-front authorization only when the dry run still matches the exact archive and
internal-only scope. Only then pin the archive to a temporary snapshot,
re-verify bundle/version/build/team/platform/Xcode build/SDK, the code-signing team, and
the digest, and upload using the `app-store-connect` method. The receipt is reserved
before upload and completed after success. If it stops while prepared, do not resend;
follow `failure-runbook.md`.

For an existing signed IPA/PKG, use `scripts/altool-upload.sh --file ... --bundle-id ...
--marketing-version ... --build-number ... --team-id ... --platform ...
--distribution-scope ... --expected-artifact-xcode-build ... --expected-uploader-xcode-build ...
--expected-sdk-version ... --developer-dir ... --provenance-output ...` and display the
identity inside the package, the installer/app signing team, and the artifact SHA-256
before approval. Do not conflate artifact and uploader build identity. altool rejects
`TESTFLIGHT_INTERNAL_ONLY`; use the `.xcarchive` workflow when that constraint is needed.
Follow `references/prerelease-xcode.md` for per-scope export settings, allowlists, and
approval phrases. Under current policy, stable external TestFlight uses `APP_STORE` +
`UPLOAD_BUILD`, and only beta external uses `TESTFLIGHT_INTERNAL_EXTERNAL` +
`UPLOAD_TESTFLIGHT_PRERELEASE_BUILD`.

After upload, do not resend the build. Wait for visibility and `processingState=VALID`
through the API.

```bash
node <skill-dir>/scripts/asc-release.mjs wait-build \
  --bundle-id com.example.app --platform IOS \
  --marketing-version 1.2.0 --build-number 42
```
