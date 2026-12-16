# app-store

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Advance App Review

Before starting, verify that the upload receipt is stable-toolchain with
`distributionScope=APP_STORE` and `eligibility=STORE_ALLOWED`. Pass the same receipt's
absolute path with `--provenance-file` to `attach-build`, `add-review-item`,
`review-snapshot`, and `submit-review-submission`. Stop on a beta, TestFlight-only,
missing, modified, or mismatched receipt.

1. Reuse an existing editable version, or dry run `create-version`.
2. Confirm every item in `references/metadata.md`, dry run `asc-screenshots.mjs` with an
   explicit bundle ID, version ID, platform, and version for each display type, then
   upload after a separate approval and confirm `COMPLETE`.
3. Dry run `attach-build` to link the same build ID as the final TestFlight build to the
   version.
4. Create a draft with `create-review-submission` and add the version with `add-review-item`.
5. Run `review-snapshot --bundle-id ... --submission-id ... --version-id ...
   --provenance-file /absolute/path/upload-provenance.json` and display the snapshot and
   hash covering every submission item, metadata, review detail, screenshots/previews,
   build, pricing and territories, phased release, and release type. Combine that with the
   human privacy/compliance confirmation to obtain explicit approval to submit for App Review.
6. Dry run `submit-review-submission` with the version ID and `reviewSnapshotSha256`, then
   execute that operation hash after approval. Monitor the review submission and
   `appVersionState`.

Do not use the legacy `appStoreVersionSubmissions` creation API. Use the current
`reviewSubmissions` + `reviewSubmissionItems` flow.


## Release

For `MANUAL`, wait for `PENDING_DEVELOPER_RELEASE` after Apple's approval. Immediately
before release, re-fetch live state with `release-snapshot --provenance-file
/absolute/path/upload-provenance.json`, display territories, pricing, build, version, and
phased release, and obtain a production approval specific to this release. Pass the same
`--provenance-file` to `release-version` so it is bound to both that snapshot hash and the
operation hash.

`release-version` re-verifies `PENDING_DEVELOPER_RELEASE` and `MANUAL`, but the API's
release request cannot be cancelled. After execution, monitor through
`PROCESSING_FOR_DISTRIBUTION` until `READY_FOR_DISTRIBUTION`.

With `AFTER_APPROVAL` or `SCHEDULED`, the App Review submission can become the effective
final release gate. `set-release-policy` also requires `--provenance-file`. Do not execute
unless release authority was explicitly approved before submission.
