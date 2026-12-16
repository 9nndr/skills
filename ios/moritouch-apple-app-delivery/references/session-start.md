# session-start

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Session start

Do this before reading anything else. It decides whether this is a first run or a resumed
release, and it prevents asking the operator for values that can be derived.

### 1. Verify prerequisites

```bash
node --version
xcodebuild -version
node <skill-dir>/scripts/credential-check.mjs identity
node <skill-dir>/scripts/asc-api.mjs self-test
```

`credential-check.mjs identity` reports the resolved Key ID, Issuer ID, and key path
without printing key material. If it fails, setup is incomplete: name the missing piece,
point at the matching section of `README.md`, and stop. Never ask the operator to paste
key contents, and never create, move, or chmod a key on their behalf.

Once identity resolves, confirm the key file and basic API access.

```bash
node <skill-dir>/scripts/credential-check.mjs validate
node <skill-dir>/scripts/asc-api.mjs request GET \
  '/v1/apps?limit=1&fields%5Bapps%5D=name%2CbundleId'
```

### 2. Determine whether a release is already in progress

Resolve a release manifest path from the conversation, repository release instructions,
or the deterministic private release directory selected for this release before asking
the operator. For a brief TestFlight or App Store delivery request with no manifest, follow
`references/brief-testflight-request.md` and create a new private manifest only after
checking the derived app/version/build against live Apple state. Ask for a path only when
there are multiple plausible resumable releases. This skill keeps no state of its own:
the manifest and the provenance receipt are the technical state. They never preserve
release authorization or an intended stop point. When resumed work has no current
conversation or repository instruction stating where to stop, ask before advancing beyond
the current phase; never infer permission from an `APP_STORE` scope.

When a manifest exists, read it and run the validator for each phase in order. Treat the
first failing phase as the current position, then confirm that position against live state
with `asc-release.mjs status` before proposing anything. Never infer the phase from the
conversation alone.

When `build.provenancePath` is set, read that receipt before any other action.

```bash
node <skill-dir>/scripts/upload-provenance.mjs read \
  --file /absolute/path/upload-provenance.json
```

A receipt with `uploadCompleted=false` means an earlier upload stopped after reserving. Go
to `references/failure-runbook.md` and do not upload again.

### 3. Check that the app exists before planning a release

```bash
node <skill-dir>/scripts/asc-release.mjs app-record-guide --bundle-id com.example.app
```

This is read-only. It reports whether the bundle ID is registered, which capabilities it
carries, whether an App Store Connect app record exists, and whether the signing assets a
first build needs are in place. When the record is missing it returns a filled-in
walkthrough. Hand that walkthrough to the operator as instructions,
including the values they must type and the fields they can never change afterwards, then
wait and re-run it rather than guessing that the record appeared.

Never present the missing app record as a skill limitation to work around. The App Store
Connect API has no endpoint that creates one, so it is a genuine platform boundary. It is
one of exactly two manual steps: the app record, which is always manual, and the signing
assets for a bundle ID that has never been built on this machine, described under
"Provisioning". Everything else in the flow is automated behind a gate, so treat any other
"do it in the web interface" instinct as a bug in the plan.

### 4. On a first run, resolve the production boundary

For the default stable workflow, set the maximum distribution scope to `APP_STORE`. Ask
only for an unresolved bundle ID and where this release should stop: internal TestFlight,
external TestFlight, App Review, or production release. Do not ask the operator to choose a
distribution scope unless they request an internal-only/TestFlight-only boundary or a
prerelease Xcode route.

Then derive everything in the table below and present a draft manifest for confirmation.
Ask for the remaining human-only values when the phase that needs them is reached, not up
front.

A brief request to upload or deliver the current app to TestFlight is a special case. When
`references/brief-testflight-request.md` resolves every required identity uniquely, select
`APP_STORE`, set `testFlightInternalTestingOnly=false`, and use internal TestFlight as the
current checkpoint. This keeps the exact build available for a later App Store continuation
without treating the TestFlight request as approval to submit or release it. If the request
explicitly includes App Store delivery, keep `APP_STORE` and use the requested App Review
or production stop point, while preserving every later approval gate. Only explicit wording
such as "internal TestFlight only" selects `TESTFLIGHT_INTERNAL_ONLY`.


## Derive, do not ask

Never ask the operator for a value in this table. They generally cannot answer it, and a
guessed value fails closed later.

| Manifest field | Derive from |
|---|---|
| `app.appId` | `asc-release.mjs status --bundle-id ID` |
| `app.teamId` | `xcodebuild -showBuildSettings` `DEVELOPMENT_TEAM` when a source root is given; otherwise confirm with the operator |
| `toolchain.expectedXcodeProductVersion`, `toolchain.expectedXcodeBuild` | `xcodebuild -version` under the chosen `DEVELOPER_DIR` |
| `toolchain.expectedSdkVersion` | `xcodebuild -version -sdk <platform sdk> SDKVersion`. This is the canonical version that `DTSDKName` encodes; never use `ProductVersion`, which differs |
| `toolchain.expectedSdkBuild` | for `APP_STORE`, `xcodebuild -version -sdk <platform sdk> ProductBuildVersion`; for either TestFlight-only scope, `null` |
| `toolchain.expectedPlatformBuild` | for `APP_STORE`, the policy entry's `storeBuildMetadata[platform].platformBuild`; for either TestFlight-only scope, `null`. `xcodebuild` does not report it, and an App Store archive's `DTPlatformBuild` is verified against it after the build |
| `toolchain.channel`, `toolchain.policyEntryId` | `toolchain-policy.mjs inspect` output `entry.channel` and `entry.id` |
| `testFlight.groupIds` | `status` `betaGroups` |
| `testFlight.localizations`, `appStore.localizations` | `status`, when a prior version exists |
| `appStore.copyright`, `appStore.releaseType`, `appStore.phasedRelease` | `status`, from the existing version |
| `build.appStoreConnectBuildId` | `asc-release.mjs wait-build`, after upload |
| `build.provenancePath` | the `--provenance-output` path chosen for that upload |

`asc-release.mjs init-manifest` performs the whole derivation in one read-only step and
writes a draft manifest with mode `0600`, refusing to overwrite an existing file:

```bash
node <skill-dir>/scripts/asc-release.mjs init-manifest \
  --bundle-id com.example.app --platform IOS \
  --out /absolute/private/release-work/release.json \
  --developer-dir /Applications/Xcode.app/Contents/Developer \
  --distribution-scope APP_STORE
```

It fills the derivable fields, leaves every human-only field null, and prints an initial
list of human inputs. The validator for the intended phase remains authoritative. Omitting
`--developer-dir` leaves `toolchain.*` null.
Omitting `--distribution-scope` selects and records `APP_STORE`; pass a TestFlight-only
scope only after the operator explicitly chooses that narrower boundary.

Derive the toolchain values by measuring the machine, then pass them through
`toolchain-policy.mjs inspect` and use its result. Never copy the example values in
`README.md` or the policy file into a manifest without measuring, and stop fail-closed on
any mismatch rather than adjusting the manifest to match the machine.

For a qualified brief request, `references/brief-testflight-request.md` may resolve the
marketing version, build number, and artifact or source coordinates. Outside that resolver,
ask for those values rather than guessing them. Never infer a TestFlight-only scope. The
following items still require a person when the phase that needs them is reached:

- Local screenshot directories per display type
- `review.demoAccountRequired` and `review.demoCredentialReference`
- All seven `compliance` flags, each confirmed individually by a person
- `review.contact.email` and `review.contact.phone`. `status` redacts these as PII, so
  they cannot be derived even when they already exist at Apple.
- Every TestFlight tester address. Never infer one from Git history, a commit author, or
  the operator's own account. An invitation reaches a real person and cannot be unsent.

### New app with no prior version

For an app that has never shipped, `status` returns no localizations, no editable version,
and possibly no beta groups. That is expected, not an error. There is nothing to derive for
metadata, so collect it from the operator when the App Review phase is reached. If the
bundle ID does not resolve to an app at all, stop: the API cannot create an app record, and
the operator must create it in App Store Connect first.


## Collect inputs

Copy `assets/release-manifest.example.json` into the operator's workspace, outside this
skill folder and outside the app repository, and write it with mode `0600`. Fill it using
"Derive, do not ask" above: measure or fetch everything derivable, and ask only for the
human-only values, when the phase that needs them is reached.

Present the draft manifest before using it. State which values were derived and from
where, so the operator can correct a wrong one before it reaches a dry run.

The full field set the manifest carries, by phase:

| Phase | Fields that must be settled |
|---|---|
| `plan` | `app.*`, `delivery.distributionScope`, `toolchain.*`, `build.marketingVersion`, `build.buildNumber`, and either `build.artifactPath` or `build.source` |
| `upload` | the above, plus `build.appStoreConnectBuildId` and `build.provenancePath` after the upload completes |
| `internal-beta` | `testFlight.audience`, `testFlight.groupIds`, `testFlight.localizations` `whatsNew` |
| `external-beta` | the above, plus beta app localization, feedback email, and the external Beta Review contact and notes |
| `app-review` | `appStore.*` per locale, screenshots per display type, `review.*`, and all seven `compliance` flags |
| `release` | `appStore.releaseType`, `earliestReleaseDate`, and `phasedRelease` |

Never ask for secret contents. The `.p8` is referenced only through `ASC_KEY_ID` and
`ASC_PRIVATE_KEY_PATH`, and demo account passwords are referenced only through
`review.demoCredentialReference`, never stored in the manifest.
