# testflight

Paths in code and inline references are relative to the skill root unless absolute. Use only the requested phase. Existing conversation authorization applies; command confirmation phrases and hashes remain required technical checks, not repeated requests for the same authorization.

## Advance TestFlight

1. Confirm `buildAudienceType`, expiry, export compliance, beta detail, and the upload
   receipt. Expect `INTERNAL_ONLY` for internal-only and `APP_STORE_ELIGIBLE` otherwise,
   but never treat the latter alone as App Store permission.
2. Set `What to Test` through `betaBuildLocalizations`.
3. Add to an internal group and include the notification audience in the approval summary.
   Create the group with `create-beta-group` and its testers with `add-beta-tester` when
   the app has none yet. `wait-build` reports `resolved.buildBetaDetailId`, which is the
   argument `set-beta-auto-notify --build-beta-detail-id ID --enabled false` needs; that
   command takes the buildBetaDetail ID, never the build ID. Then pass the same upload
   receipt to `add-beta-group` with `--provenance-file` and verify scope against the live
   audience. Skip `add-beta-group` for a group with `hasAccessToAllBuilds`, which already
   has the build. Internal testing does not create a Beta App Review.
4. For external testing, complete beta app localization, feedback email, review contact,
   and demo access.
5. Dry run `submit-beta-review` with the same `--provenance-file` and execute after a
   separate approval. Reject an internal-only receipt before external review. Monitor
   through `APPROVED` / `REJECTED`.
6. On rejection, report the reason and stop. Do not auto-fix or auto-resubmit.
