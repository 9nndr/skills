# Resolve a brief TestFlight request

Use this reference when the operator asks for an outcome such as "Upload this app to
TestFlight" without spelling out the bundle ID, version, build number, workspace, scheme,
or distribution scope.

The short request identifies one release only. Resolve every omitted value from the current
repository, its release instructions, Xcode build settings, and live App Store Connect
state. It does not waive the operation-specific approval gates for an App Store-capable
upload, App Review submission, or production release. Never fill a gap from a display name,
a stale example, or a previous app.

## Default interpretation

When the request is imperative and names TestFlight but does not explicitly request an
internal-only restriction, external testers, App Review, or production release, interpret
the requested outcome as:

- Build the current repository's next stable Apple-platform build when no matching archive
  is already available.
- Use `APP_STORE` as the maximum distribution scope and
  `testFlightInternalTestingOnly=false`.
- Stop at the internal TestFlight checkpoint when the exact build is `VALID`,
  `APP_STORE_ELIGIBLE`, and available to the selected existing internal audience.
- Preserve the upload provenance so the same build can later continue to external
  TestFlight, App Review, and the App Store under their own approval gates.

Ordinary wording such as "upload", "send", "put", or "release to TestFlight" describes
the desired outcome; it does not require the operator to know whether an archive must be
created first. If the operator explicitly says "upload only" and supplies an existing
artifact, honor that narrower stop. A read-only request such as "check whether it can be
uploaded" never authorizes a mutation.

An explicit request for App Store delivery keeps `APP_STORE` and changes the planned stop
point to App Review or production release as requested. Resolve the same release
coordinates, but collect the required metadata and human decisions at the relevant phase
and preserve the normal submission and release approvals. External testers or a public
link use the external TestFlight workflow and its separate gates.

Only explicit wording such as "internal TestFlight only", "Internal Only", or "do not
make this build App Store eligible" selects `TESTFLIGHT_INTERNAL_ONLY`. That restriction
cannot be inferred merely because the first audience is internal. When every other input
is unambiguous, the explicit internal-only request may use the bounded automation in
`internal-testflight-automation.md`.

| Request | Interpretation |
|---|---|
| `Upload this app to TestFlight.` / `TestFlightにアップロードして。` | Resolve one stable `APP_STORE` build, deliver it to internal TestFlight under the normal per-operation gates, and preserve App Store eligibility |
| `Can this app be uploaded to TestFlight?` | Read-only feasibility check; do not mutate |
| `Create the archive only.` | Stop after the archive requested by the operator |
| `Deliver this app to TestFlight and the App Store.` | Use `APP_STORE`; stage in TestFlight, then continue through separately approved App Review and release gates |
| `Deliver this app to internal TestFlight only.` | Use explicit `TESTFLIGHT_INTERNAL_ONLY` bounded automation when every input qualifies |
| `Upload to external TestFlight.` | Use stable `APP_STORE` and the separately gated external workflow |

## Resolution order

Resolve and cross-check inputs in this order. Explicit operator values always override a
derived candidate, but must still pass the same live checks.

### 1. Repository and release state

- Use the repository containing the current working directory unless the operator names a
  different source root.
- Read repository instructions, release scripts, CI configuration, and recent completed
  release state before filesystem discovery.
- Resume a manifest or upload receipt only when its app, source, version/build, and scope
  match the current request. A prepared `uploadCompleted=false` receipt invokes the
  failure runbook and blocks a new upload.
- Require a clean Git working tree, including untracked non-ignored files. Do not silently
  ship local edits. This mode does not commit or push Git changes unless the operator or
  repository release procedure separately authorizes that work.
- Run the repository's documented tests and release-environment checks before archiving.
  TestFlight is a delivery channel, not an application environment selector.

### 2. Workspace, project, scheme, and platform

Prefer, in order:

1. A repository release command or documented workspace/project and scheme.
2. A matching prior completed manifest for the same repository and app.
3. A unique first-party candidate discovered with `xcodebuild -list -json`.

Ignore dependency and generated candidates below directories such as `Pods`, `.symlinks`,
`.dart_tool`, `build`, and DerivedData, plus an embedded
`*.xcodeproj/project.xcworkspace`. A Flutter repository normally resolves through its
first-party `ios/*.xcworkspace`, not `Pods.xcodeproj` or the project-internal workspace.

`xcodebuild -list` may expose dependency schemes from CocoaPods or Swift packages. Keep
only repository-owned schemes whose Release build settings produce the app product type
and expected first-party target; dependency frameworks, bundles, privacy targets, Pods
aggregates, and test targets are not app candidates. Stop if more than one app-producing
scheme remains.

Use `xcodebuild -showBuildSettings` for the selected Release scheme to derive platform,
`PRODUCT_BUNDLE_IDENTIFIER`, and `DEVELOPMENT_TEAM`. Stop if multiple first-party
workspace/scheme/app candidates remain or if build settings disagree with repository
signing configuration.

### 3. App identity

Resolve the App Store Connect app from the derived bundle ID, then cross-check the
platform, team, app record, bundle-ID registration, capabilities, and signing assets. A
display name alone never identifies the target. Stop when no app record exists, more than
one platform is plausible, or signing is not ready.

### 4. Marketing version and build number

- Read the marketing version from the repository's canonical version source and Release
  build settings. For Flutter, reconcile `pubspec.yaml`, generated Flutter configuration,
  and any repository build-environment verifier instead of trusting a stale generated
  file.
- Never increment the marketing version automatically.
- Fetch every App Store Connect build for the same app, platform, and marketing version,
  including processing and expired builds.
- When build numbers are positive integers, select the canonical source build number if it
  is greater than every live number; otherwise select `highest live build + 1`. With no
  prior build, use the positive source number, or `1` when the project has no meaningful
  number.
- Stop instead of inventing an ordering for dotted, nonnumeric, conflicting, or
  independently managed build-number formats.

The selected build number is bound in the private manifest and archive command. Do not
rewrite a canonical version file merely to record the derived number unless the repository
release procedure requires that edit and the operator authorized source changes.

### 5. Application environment

Inspect repository release documentation and deterministic environment checks. Use an
environment only when one release default is documented and verifiable. If development,
staging, and production are all plausible, ask one concise environment question and do
not equate TestFlight with production.

### 6. Xcode and toolchain

Discover installed Xcode applications and select a stable installation only when its
ProductVersion, build ID, SDK version/build, platform, and selected scope exactly match a
current policy entry. The ordinary brief request uses `APP_STORE`; only explicit
internal-only wording selects `TESTFLIGHT_INTERNAL_ONLY`. Do not follow `xcode-select` into
a beta installation when a qualifying stable Xcode exists. Beta, RC, expired, or partial
matches do not qualify for a brief request.

### 7. Internal audience

Use live beta-group data. Prefer the unique existing internal group already selected by a
matching completed manifest; otherwise accept a unique internal
`hasAccessToAllBuilds=true` group. State the group name and reach before the first
mutation. Do not create groups, add testers, send invitations, enable public links, or
choose among multiple plausible audiences in this mode.

### 8. Tester-facing metadata

Use the app's primary locale or the locale from the latest completed internal build. Build
a concise factual What to Test summary from repository release notes, commits since the
previous completed release, and verified test results. When no exact change boundary is
available, use a neutral internal-testing message that asks testers to verify launch and
the current app flows; do not invent features. Record the exact text in the private
manifest before its metadata dry run.

If Apple has already created an empty localization for the processed build, update that
resource rather than attempting a duplicate create. This metadata step remains bounded to
the exact processed build and locale.

### 9. Private release paths

Choose a new mode-`0700` release directory outside both the app and skill repositories,
with mode-`0600` manifest, metadata, and provenance files. On macOS, default to
`~/Library/Application Support/apple-app-delivery/releases/<bundle-id>/<version>-<build>/`
unless repository instructions define another private release root. Never put release
state or credentials in Git.

## Proceed or ask

Before the first mutation, send one non-blocking summary containing:

- Repository and exact workspace/project plus scheme
- Bundle ID, platform, and team
- Application environment and its verifier
- Marketing version and derived build number
- Stable Xcode and SDK identity
- `APP_STORE` by default, `testFlightInternalTestingOnly=false`, the internal TestFlight
  checkpoint, and the internal group. If internal-only was explicit, report that narrower
  scope and that the build cannot continue to external testing or the App Store
- Any explicitly requested App Review or App Store stop point, while stating that its
  submission and release approvals have not yet been granted
- What to Test locale/text source

When every item is unique and all preflight checks pass, proceed to the first dry run
without asking the operator to reconfirm the summary. On the default `APP_STORE` path,
present each operation's normal approval phrase and hash before execution. Only an explicit
Internal Only request that qualifies for bounded automation may continue without asking
the operator to echo those operation hashes.

Ask one concise question containing only unresolved choices when any of these is true:

- Multiple apps, workspaces/projects, schemes, platforms, environments, or internal
  audiences are plausible.
- The working tree is dirty, release instructions conflict, or source/generated versions
  disagree.
- The marketing version cannot be read, the build-number rule is not deterministic, or
  the candidate already exists at Apple.
- No stable allowlisted toolchain, app record, signing assets, existing internal audience,
  or trustworthy release configuration is available.
- A prior upload may have occurred but its receipt or Apple result is unresolved.

The answer resolves only the named ambiguity. After it is resolved, continue with the same
one-release plan unless the app, source, scope, or stop point changed. Use per-operation
approvals for the default `APP_STORE` path. Use one-request internal-TestFlight automation
only when the operator explicitly selected `TESTFLIGHT_INTERNAL_ONLY` and every condition
in that reference still holds.
