# preflight

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Plan and preflight

Validate the schema v2 manifest per phase. Choose the current point from `plan`, `upload`,
`internal-beta`, `external-beta`, `app-review`, and `release`. Phases after upload require
`build.appStoreConnectBuildId` and `build.provenancePath`, and a TestFlight-only scope
never advances to an App Store phase. That hash is a release record. For every mutating
operation, include the `planSha256` from that operation's own dry run in the approval
summary, or record and verify it internally when bounded automation applies.

```bash
node <skill-dir>/scripts/validate-manifest.mjs /absolute/path/release.json --phase plan
node <skill-dir>/scripts/asc-api.mjs self-test
node <skill-dir>/scripts/asc-release.mjs status \
  --bundle-id com.example.app --platform IOS
```

Pass credentials through the `ASC_KEY_ID`, `ASC_ISSUER_ID`, and `ASC_PRIVATE_KEY_PATH`
environment variables. Prefer a team key with App Manager privileges.

Preflight must verify all of the following.

- Use stable Xcode by default. Resolve the active policy file from the actual helper defaults and compare the selected Xcode build, SDK identifiers and archive metadata exactly. Do not copy toolchain versions from an old example.
- For beta use or an expired policy, verify current Apple requirements and follow `references/prerelease-xcode.md`. Do not edit an existing policy or receipt; add a reviewed dated policy only within the requested scope.
- A completed receipt remains evidence under its receipt-bound policy. Reuse for a later operation only when current helper validation accepts it; never bypass provenance or expiry checks.
- App record, bundle ID, and signing/provisioning entitlements
- Existing builds with the same version/build number
- Current beta groups, editable App Store version, and active review submission
- Manual checks for contracts, privacy, pricing and territories, and export compliance
