# Stable internal-TestFlight automation

Use this reference only when the operator explicitly requests a stable-Xcode delivery whose
maximum scope and stop point are both internal TestFlight. `TESTFLIGHT_INTERNAL_ONLY` is an
irreversible distribution restriction, not the default for an internal tester audience.
Its purpose is to let an operator authorize the expected sequence once, while retaining
per-operation dry runs, hashes, identity checks, receipts, and fail-closed behavior.

When the operator explicitly selected Internal Only but did not spell out other release
coordinates, first read and apply
[`brief-testflight-request.md`](brief-testflight-request.md). The resolver may supply those
coordinates only after the internal-only boundary itself is explicit.

## Qualifying authorization

Treat one natural-language request as up-front authorization when it explicitly provides
the internal-only boundary and destination, and either provides or lets the brief-request
resolver deterministically supply the remaining coordinates:

- The app/source, workspace or project, and scheme
- The marketing version and build number
- `TESTFLIGHT_INTERNAL_ONLY`
- Internal TestFlight as the final destination
- An explicit instruction to upload or deliver the current app/build to TestFlight

For example:

```text
Deliver 1.2.0 (42) from App.xcworkspace / App to internal TestFlight only.
```

The following does not qualify because it uses the default App Store-capable path:

```text
Upload this app to TestFlight.
```

It must use `APP_STORE`, `testFlightInternalTestingOnly=false`, and the normal
per-operation archive/upload approvals. Do not reinterpret it as Internal Only.

Repository instructions or an already validated release manifest may supply the bundle
ID, team ID, platform, exact source root, Xcode location, and existing all-builds internal
group. State any derived values before the first mutation. If there is more than one
plausible value for a required identity, stop and ask; do not choose by display name.

A brief, explicit internal-only imperative authorizes the one next build resolved from the
current repository; a generic preference such as "always automate releases" does not. A prior authorization
does not carry to a different source snapshot, version, build number, app, scope, or later
conversation.

## Allowed operations

The single authorization permits only this ordered sequence:

1. Read-only prerequisite, source, signing, toolchain-policy, and live App Store Connect
   checks.
2. Validate or create the private release manifest for the stated internal-only release.
3. Dry-run and create the signed archive with `CREATE_TESTFLIGHT_ARCHIVE` and its exact
   operation `planSha256`.
4. Inspect and hash the completed archive.
5. Dry-run and upload that archive with `UPLOAD_TESTFLIGHT_ARCHIVE`, its exact operation
   `planSha256`, and `ALLOW_PROVISIONING_UPDATES` when the unchanged upload plan requires
   it.
6. Wait until the exact uploaded build is visible and `processingState=VALID`.
7. Confirm the archive declares `ITSAppUsesNonExemptEncryption=false` and Apple's build
   state agrees. No export-compliance mutation is authorized.
8. Dry-run and create or update only the TestFlight build localization whose locale and
   `whatsNew` text are already fixed in the release manifest. Supply `SET_BETA_METADATA`
   and that operation's exact `planSha256` mechanically.
9. Verify that an existing internal group with `hasAccessToAllBuilds=true` can receive the
   build, validate the manifest through `internal-beta`, and stop.

The agent must run each dry run and use only the phrase and hash printed for that exact
operation. The user does not need to copy them into chat. Do not weaken or bypass the
helpers' checks, and never reuse a hash between operations.

## Preconditions and stop conditions

Before the first mutation, and again where the normal workflow requires it, verify:

- Stable Xcode and SDK exactly match a current allowlisted policy entry for
  `TESTFLIGHT_INTERNAL_ONLY`; beta, RC, expired, or partially matching entries do not
  qualify.
- The app record, bundle ID, signing team, marketing version, build number, source root,
  workspace/project, scheme, and archive destination are exact.
- The Git working tree is clean and the repository's release environment is uniquely
  selected and verified.
- The same version/build number is absent from App Store Connect.
- Signing assets are ready.
- The release manifest fixes `testFlight.audience=internal`,
  `build.testFlightInternalTestingOnly=true`, localization text, and an existing internal
  group whose live state has `hasAccessToAllBuilds=true`.
- The provenance output is a new private path outside both the app and skill repositories.

Stop without expanding the authorization when:

- Any target or input changes after a dry run, including the source snapshot or archive
  digest.
- Apple already has the version/build, the internal group is missing or not all-builds,
  or any live resource is ambiguous.
- A receipt has been reserved with `uploadCompleted=false`. Preserve it and follow the
  failure runbook; never blindly retry.
- The archive omits `ITSAppUsesNonExemptEncryption`, reports a value other than `false`,
  or Apple reports a conflicting or unresolved encryption state.
- Metadata differs from the validated manifest or requires a legal, privacy, contact, or
  policy decision.
- Any helper, policy, signing, upload, processing, provenance, or manifest validation
  fails.

Report the failure and the smallest decision or correction needed. A corrected input or
new dry-run hash after a stop requires a fresh authorization when it changes any identity
listed in the qualifying request.

## Explicitly excluded

This mode never authorizes:

- Prerelease Xcode or `TESTFLIGHT_INTERNAL_EXTERNAL`
- Creating, deleting, or changing TestFlight groups
- Adding testers, changing tester access, sending invitations, or notifications
- External TestFlight or Beta App Review
- Making or correcting an export-compliance declaration
- App Store metadata, screenshots, build attachment, App Review, pricing, release policy,
  phased release, submission, or production release
- Developer Portal provisioning outside what Xcode may update during the exact approved
  upload
- Destructive operations or a retry whose remote result is uncertain

Every excluded operation uses the normal separate approval gate, even if it appears useful
for completing the release.
