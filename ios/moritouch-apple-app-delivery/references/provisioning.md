# provisioning

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Provisioning

Everything the Developer Portal needs, apart from the app record and the first-build
signing assets below, can be created through gated commands. Use them instead of sending a
beginner to the portal to guess at capabilities.

```bash
node <skill-dir>/scripts/asc-release.mjs list-bundle-ids --bundle-id com.example.app
node <skill-dir>/scripts/asc-release.mjs provision-bundle-id \
  --bundle-id com.example.app --name 'Example App' [--bundle-id-platform UNIVERSAL]
node <skill-dir>/scripts/asc-release.mjs provision-capability \
  --bundle-id com.example.app --capability APPLE_ID_AUTH [--settings-file /absolute/settings.json]
```

Sign In with Apple is called `APPLE_ID_AUTH` in the API, not `SIGN_IN_WITH_APPLE`. The
command accepts the portal wording as an alias and reports both in the approval summary.
With no `--settings-file`, `APPLE_ID_AUTH` is enabled as a primary App ID
(`PRIMARY_APP_CONSENT`); pass settings to group it under a different primary App ID.

Both commands refuse to duplicate an existing bundle ID or capability, and they re-check
live state after approval and before writing. Enabling a capability can invalidate existing
provisioning profiles, so say that in the approval summary. Provisioning never resolves an
app record, so it works before one exists.

### The first build on a new bundle ID

Registering the bundle ID and its capabilities is not enough to sign. A distribution
certificate and an App Store provisioning profile must exist too, and the certificate's
private key must be in this Mac's Keychain. `xcode-upload.sh archive` deliberately creates
none of it: it runs with the App Store Connect key blocked and without
`-allowProvisioningUpdates`, so a first archive on a new bundle ID fails to sign until the
assets exist.

`app-record-guide` reports this under `signing`. When `signingAssetsReady` is false, hand
the operator `signing.firstBuildGuide` and stop, exactly as with a missing app record. They
create the assets once, either through Xcode's automatic signing or by running
`xcodebuild -allowProvisioningUpdates` themselves, outside this skill. Then re-run the
command instead of assuming the assets appeared. This is a deliberate boundary, not a
missing feature: creating signing assets is the one place where Xcode's own account gets
the private key into the Keychain, which the API cannot do.

### TestFlight groups and testers

Groups and testers are created through gated commands, so a new app does not need manual
TestFlight setup.

```bash
node <skill-dir>/scripts/asc-release.mjs create-beta-group \
  --bundle-id com.example.app --app-id APP_ID \
  --name 'Internal Testers' --internal true
node <skill-dir>/scripts/asc-release.mjs add-beta-tester \
  --bundle-id com.example.app --group-id GROUP_ID --email tester@example.com
```

`--internal` is required, because internal and external are different audiences, not a
default. An internal group takes only App Store Connect users on this team, and
`add-beta-tester` refuses an address that is not one of them, or that holds no role
allowing internal testing, or that cannot see the app. An external group reaches people
outside the team and needs Beta App Review before anyone can install.

Public links are refused by `create-beta-group`. A link admits anyone holding the URL, and
this skill has no gate for that; it belongs in App Store Connect as a separate decision.

Tester addresses are personal data. The dry run prints only a mask such as
`t****r@example.com`, while the approval hash still covers the exact address, so
approving a hash still approves exactly one person. Read the mask back to the operator and
confirm it against what they gave you.

`--has-access-to-all-builds true` makes an internal group receive every future build
automatically, with no per-build approval. It is off by default, and when it is on
`add-beta-group` refuses that group: Apple rejects an explicit build link there, and both
commands say so instead of letting an approved plan fail at Apple.
