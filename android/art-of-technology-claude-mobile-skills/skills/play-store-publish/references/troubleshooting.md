# Troubleshooting Play uploads

Diagnose in this order. Each step rules out the ones below it, and a failure at step 1 produces
misleading errors at every later step.

1. **Auth.** `fastlane run validate_play_store_json_key json_key:key.json`, or
   `python3 references/upload_aab.py whoami --package … --key …`.
2. **Artifact.** Is it signed, with the right key, at a fresh `versionCode`?
3. **App state.** Has this app ever had a published release? Are there pending Console changes?
4. **Track.** Does the named track exist?
5. **Content.** Target API level, restricted permissions, missing declarations.

## Table

| Symptom / error text | Cause | Fix |
|---|---|---|
| `Your Android App Bundle is signed with the wrong key` / `APK signature is invalid or does not exist` | Signed with a key Play does not recognise as this app's upload key — typically the debug key, a CI-generated key, or the wrong alias | `keytool -printcert -jarfile app-release.aab` and compare the SHA-256 against Play Console → Release → Setup → App signing → *Upload key certificate*. If they differ, re-sign. If the upload key is genuinely lost, request an **upload key reset** in that same page — the app signing key is untouched, so the app stays updatable |
| `You uploaded an APK or Android App Bundle that is not signed` | `bundletool build-apks` without `--ks` (signs with a debug key), or a Gradle `signingConfig` that silently did not apply | Confirm the release build type has `signingConfig = signingConfigs.getByName("release")`; run `./gradlew signingReport`. Sign `.aab` with `jarsigner`, not `apksigner` |
| `Version code N has already been used` / `APK specifies a version code that has already been used` | The `versionCode` collides with any artifact ever uploaded to this app, including deleted drafts and other tracks | Bump `versionCode`. Version codes are permanently consumed and never reusable. Automate it (`versionCode = <CI build number>`) rather than hand-editing |
| `Version code N has already been used` on a *retry* of a failed run | The bundle actually uploaded before the run failed later in the edit | Do not rebuild with the same code. Either promote the already-uploaded code, or bump |
| `Only releases with status draft may be created on draft app` | The app has never had a live release, so Play only accepts draft releases from the API | Upload with `status: "draft"` (`release_status: "draft"` in supply, `status: draft` in the Action), commit, then finish the store listing and every App content declaration and publish once from the Console. After the first live release, `completed` and `inProgress` work |
| `Track "qa-team" could not be found` | Named closed track does not exist | Create it in Play Console, or `POST /edits/{editId}/tracks`. Valid defaults are `internal`, `alpha`, `beta`, `production` — note the closed track is `alpha`, not `closed`, and open is `beta`, not `open` |
| `The track internal is not enabled for this app` | Testing track never set up (no tester list) | Configure the track once in Play Console |
| `401 Invalid Credentials` | Expired/invalid token, wrong scope, or clock skew on the runner | Re-mint the token with `https://www.googleapis.com/auth/androidpublisher`; check the runner clock |
| `403 The current user has insufficient permissions to perform the requested operation` | Service account not invited in Play Console, or invited without access to this app / without release permissions | Play Console → Users and permissions → confirm the `…iam.gserviceaccount.com` address is listed with the app and *Release to testing tracks* / *Release to production* |
| `403 Google Play Android Developer API has not been used in project N before or it is disabled` | API not enabled in the Cloud project that owns the key | `gcloud services enable androidpublisher.googleapis.com` in that project |
| Intermittent 403 immediately after setup | Play Console grant has not propagated | Wait a few minutes; retry once |
| `404 No application was found for the given package name` | Typo in the package name, or the app entry does not exist | The API cannot create apps. Create it in Play Console first |
| `Changes cannot be sent for review automatically. Please set the query parameter changesNotSentForReview to true` | The app has pending Console changes, or has never been reviewed | Commit with `changesNotSentForReview=true`, then press **Send for review** in the Console once. Note this leaves the release unsubmitted — it will sit there indefinitely if nobody presses the button |
| `changesNotSentForReview must not be set` (the inverse) | You set the flag on an app that does not need it | Drop the parameter |
| `Edit has already been committed` / `editAlreadyCommitted` | The edit was committed once and reused, or two runs raced | Insert a fresh edit. Add a CI `concurrency` group so two releases cannot overlap |
| `The Edit has expired` / edit not found | Edits are short-lived and transactional; a long build between insert and commit ran out the clock | Insert the edit **after** the build, not before. Never hold an edit open across a Gradle build |
| `Cannot update a release with status completed` / rollout fields rejected | `userFraction` set on a `completed` or `draft` release | `userFraction` is only valid with `inProgress` or `halted`. Draft releases cannot carry a rollout percentage at all |
| `inAppUpdatePriority cannot be updated` | The release has already begun rolling out | Immutable after rollout. To change it, halt and create a new release with a new `versionCode` |
| Older versions vanish from a track after an upload | The track write omitted previous `versionCodes` | `versionCodes` *"must include version codes to retain from previous releases."* Re-write the track with the full set, or use `--retain-existing` |
| `Your app currently targets API level N and must target at least API level M` | Below the current Play target-API floor — a hard block at upload, not a review rejection | Raise `targetSdk`. As of research (2026-08-05): from **August 31, 2026** new apps and updates must target **API 36** (phone/tablet); Wear OS and Automotive API 35; TV and XR API 34. An extension to **November 1, 2026** can be requested per-app in Play Console |
| `You need to use a different package name because "com.example.app" already exists` | Package name taken, possibly by your own deleted draft app | Package names are globally unique and permanently burned. Pick a new one |
| Upload rejected for a restricted permission | Manifest declares a permission with no approved declaration | See the `play-store-listing` skill (`skills/play-store-listing/references/restricted-permissions.md`) |
| `The Android App Bundle contains a file with an invalid name` / native lib errors | Non-ASCII or overlong paths, or `.so` files outside `lib/<abi>/` | Fix the packaging; validate locally with `bundletool build-apks` before uploading |
| App uploads fine but never appears to testers | Release committed as `draft`, or committed with `changesNotSentForReview` and never submitted | Check Play Console → the track's release page. Draft and unsubmitted releases look identical to "uploaded" in CI logs |
| Release stuck in "In review" / "Pending publication" | Normal for a first release, a new developer account, a policy-sensitive change, or a manual-publishing app | Wait. Do not re-upload — a second submission can restart the queue. Check Publishing overview for a *Managed publishing* toggle that is holding changes back |
| `Your app cannot be published until you complete the following:` list | App content declarations incomplete | Run the `play-store-listing` skill; every item in Play Console → App content must be green |

## Pre-flight checks worth automating

```bash
# 1. Is it actually signed, and with which certificate?
keytool -printcert -jarfile app/build/outputs/bundle/release/app-release.aab

# 2. What version code is in the bundle?
bundletool dump manifest --bundle=app-release.aab --xpath=/manifest/@android:versionCode

# 3. What does it target?
bundletool dump manifest --bundle=app-release.aab \
  --xpath=/manifest/uses-sdk/@android:targetSdkVersion

# 4. Which permissions will trigger a declaration form?
bundletool dump manifest --bundle=app-release.aab --xpath=/manifest/uses-permission/@android:name

# 5. Will it fit under the 4 GB per-install download cap?
bundletool build-apks --bundle=app-release.aab --output=/tmp/app.apks --mode=universal
bundletool get-size total --apks=/tmp/app.apks

# 6. Does auth work at all?
python3 references/upload_aab.py whoami --package com.example.app --key play-store-key.json
```

Run 1–4 in CI before the upload step. Each one turns a confusing API error into an obvious local
failure.

## When to stop retrying

Do not re-run an upload more than once against the same failure. Two specific traps:

- Re-running after a **partial** success burns a version code and produces a
  "version code already used" error that looks like a different bug.
- Re-submitting a release that is already in review can push it back to the end of the queue.

Read the error text, fix the cause, then run once.
