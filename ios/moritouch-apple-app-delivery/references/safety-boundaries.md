# Safety boundaries


- Keep `.p8` contents, JWTs, `Authorization` headers, signed upload URLs, and demo
  account passwords out of chat, command output, audit logs, and Git. Accept private
  keys only as local absolute paths, and never inside the app repository or the archive
  `--source-root`.
- Do not create or infer the initial app record, contract acceptance, tax and banking
  details, App Privacy disclosures, age ratings, content rights, or export compliance
  legal determinations on App Store Connect.
- Never identify a target by display name alone. Resolve the app ID from the bundle ID
  and confirm platform, version, build number, build ID, group ID, and version ID
  against live responses.
- Always re-fetch the same target immediately before writing. Never treat a `409` as
  success, and never blindly retry a POST.
- Default the release type to `MANUAL`. Use `AFTER_APPROVAL` and `SCHEDULED` only when
  explicitly requested, after explaining that no separate release gate may remain after
  review approval.
- Treat `--distribution-scope` as the maximum reach. The default and production value is
  `APP_STORE`. Stable external TestFlight also uses `APP_STORE` under current policy, but
  App Review and release still require their own later approvals. `TESTFLIGHT_INTERNAL_ONLY`
  is internal only, and `TESTFLIGHT_INTERNAL_EXTERNAL` is currently beta internal/external
  only. Neither may proceed to the App Store. Never choose either TestFlight-only scope
  merely because the first audience is an internal TestFlight group.
- Set `testFlightInternalTestingOnly` to `true` only for the internal-only scope, and
  `false` otherwise. The `false` required for external TestFlight is not App Store
  permission.
- Produce a receipt for every upload with `--provenance-output`, stored outside the
  repository with mode `0600`. The uploader reserves a receipt with
  `uploadCompleted=false` before sending and completes it only after success. Never use a
  prepared receipt for a later operation. On failure, reconcile the upload at Apple using
  `references/failure-runbook.md`. Reject beta or TestFlight-only provenance for every
  App Store build attach, review, and release operation. Never edit a receipt.
- Receipts and source/archive hashes are not cryptographic attestations against the same
  OS user. When stronger guarantees are required, build from a dedicated build user or an
  isolated CI without App Store Connect keys, and hand a hash-verified immutable
  archive/artifact to a separate upload/release identity.
- Never implicitly reply to a review rejection, resubmit, delete, change pricing or
  territories, or alter phased release state.
- A general wish to "handle it consistently" is not permission to release to production
  this time.
