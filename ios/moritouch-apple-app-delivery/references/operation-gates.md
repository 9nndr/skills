# operation-gates

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Approval gates

This is the default path, and it remains mandatory for every operation outside the
explicitly bounded stable internal-TestFlight automation above. Immediately before each gate, display the
app name, bundle ID, platform, marketing
version, build number, Apple resource ID, target group or version, release type, and the
`planSha256` produced by that operation's own dry run. If anything changed, redo the dry
run and obtain approval again. Never substitute a whole-manifest hash for a per-operation
hash.

| Gate | Command | Required explicit approval |
|---|---|---|
| Register a bundle ID | `provision-bundle-id` | `CREATE_BUNDLE_ID` |
| Enable a bundle ID capability | `provision-capability` | `ENABLE_CAPABILITY` |
| Create archive for APP_STORE | `xcode-upload.sh archive` | `CREATE_ARCHIVE` |
| Create stable internal-only TestFlight archive | `xcode-upload.sh archive` | `CREATE_TESTFLIGHT_ARCHIVE` |
| Create beta TestFlight-only archive | `xcode-upload.sh archive` | `CREATE_TESTFLIGHT_PRERELEASE_ARCHIVE` |
| Upload archive for APP_STORE | `xcode-upload.sh upload` | `UPLOAD_ARCHIVE` |
| Upload stable internal-only TestFlight archive | `xcode-upload.sh upload` | `UPLOAD_TESTFLIGHT_ARCHIVE` |
| Upload beta TestFlight-only archive | `xcode-upload.sh upload` | `UPLOAD_TESTFLIGHT_PRERELEASE_ARCHIVE` |
| Update Xcode provisioning | `xcode-upload.sh upload` | `ALLOW_PROVISIONING_UPDATES` |
| Upload IPA/PKG for APP_STORE | `altool-upload.sh` | `UPLOAD_BUILD` |
| Upload beta external TestFlight-only IPA/PKG | `altool-upload.sh` | `UPLOAD_TESTFLIGHT_PRERELEASE_BUILD` |
| Declare export compliance on a build | `set-build-encryption` | `SET_EXPORT_COMPLIANCE` |
| Set TestFlight localizations | `create/update-beta-build-localization`, `create/update-beta-app-localization` | `SET_BETA_METADATA` |
| Set the external Beta Review contact and notes | `update-beta-review-detail` | `SET_BETA_REVIEW_DETAILS` |
| Change tester notification | `set-beta-auto-notify` | `SET_TESTER_NOTIFICATION` |
| Create a TestFlight group | `create-beta-group` | `CREATE_BETA_GROUP` |
| Invite a TestFlight tester | `add-beta-tester` | `ADD_BETA_TESTER` |
| Add to a TestFlight group | `add-beta-group` | `ADD_TO_BETA_GROUP` |
| Submit for external Beta Review | `submit-beta-review` | `SUBMIT_BETA_REVIEW` |
| Create an App Store version | `create-version` | `CREATE_APP_STORE_VERSION` |
| Set App Store metadata or copyright | `create/update-app-store-localization`, `set-version-copyright` | `SET_APP_STORE_METADATA` |
| Upload screenshots | `asc-screenshots.mjs upload` | `UPLOAD_SCREENSHOTS` |
| Attach a build to a version | `attach-build` | `ATTACH_BUILD` |
| Set App Review contact, demo access, notes | `create/update-app-review-detail` | `SET_APP_REVIEW_DETAILS` |
| Create a review submission draft | `create-review-submission` | `CREATE_REVIEW_DRAFT` |
| Add a version to a review submission | `add-review-item` | `ADD_REVIEW_ITEM` |
| Submit for App Review | `submit-review-submission` | `SUBMIT_APP_REVIEW` |
| Set the release policy | `set-release-policy` | `SET_RELEASE_POLICY` |
| Configure phased release | `create/update-phased-release` | `CONFIGURE_PHASED_RELEASE` |
| Manual App Store release | `release-version` | `RELEASE_TO_APP_STORE` |

Every one of these is a dry run until the exact phrase and that dry run's
`planSha256` are supplied. In the bounded automation mode, the agent supplies those values
to the helper after its own verification; the operator does not echo them.

Outside bounded automation, add `--execute --confirm PHRASE --plan-sha256 HASH` only after
explicit approval in the conversation. Inside bounded automation, add them only after the
matching dry run passes every check in the automation reference. Never carry an earlier
stage's phrase or hash forward to a later stage. If a hash does not match at execution
time, stop, identify what changed, and do not silently broaden the authorization.
