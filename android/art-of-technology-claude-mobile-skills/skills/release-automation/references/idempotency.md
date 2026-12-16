# Idempotency, irreversibility, and the GATE protocol

How to behave on a re-run, what can never be undone, and when to stop and ask. An agent that gets
this wrong does not fail loudly — it burns a build number, de-lists a working release, or ships to
100% of users while looking helpful.

Marks: `[plugin: path]` — taken from that page in this plugin, inheriting its confidence.

---

## 1. Re-run behaviour

### Safe to re-run, unchanged, any number of times

Run these freely. If in doubt about state, re-running one of these is how you find out.

- Every audit: `app-store-review`, `play-store-listing`, and the greps and `plutil` reads inside them.
- Every discovery command: `xcodebuild -list -json`, `-showBuildSettings`, `./gradlew projects`,
  `./gradlew :app:tasks --all`, `android describe`.
- `mobile-release-doctor`, and every credential check in `credentials.md` §3.
- `altool --validate-app` — explicitly consumes **no** build number.
- `validate_play_store_json_key`, and `upload_aab.py whoami` (inserts an edit, deletes it).
- Screenshot and preview-video generation. Overwrites its own outputs; that is the point.
- ffmpeg and ffprobe.
- Writing metadata files, `PrivacyInfo.xcprivacy`, purpose strings, `signingConfigs`, `ExportOptions.plist`,
  CI workflows, `Fastfile`. Diff before overwriting a file a human may have edited.
- `bundletool` / `apksigner` / `codesign` verification.

### Re-runnable but not free

| Action | On re-run | Do this instead |
| :--- | :--- | :--- |
| `./gradlew bundleRelease` | Rebuilds; same `versionCode` unless bumped | Fine. Bump only when uploading |
| `xcodebuild archive` | Rebuilds; minutes on CI | Fine |
| Version bump | **Bumps again.** Two runs, two bumps, a gap in the sequence | Read the current value first; bump only if the target is not already set |
| `deliver` metadata push | Overwrites store metadata from local files — *"largest blast radius"* of the upload paths `[plugin: skills/app-store-publish/SKILL.md §1]` | Never re-run to "make sure it took". Read store state first |
| `match` (non-`--force`) | Reuses existing material; safe | Fine. `--force` regenerates and invalidates |

### Not idempotent — the four that bite

**1. Build numbers and version codes are consumed on upload and never reusable.**

Both stores. Including by a build that was **rejected or deleted**
`[plugin: skills/ios-build-sign/SKILL.md]`, `[plugin: skills/play-store-publish/SKILL.md]`. On iOS the
number is inside the signed binary, so raising it means a rebuild, not a re-upload.

A re-upload at the same number **cannot succeed**, so a blind retry wastes the number as well as the
time `[plugin: skills/app-store-publish/SKILL.md step 7]`.

Correct behaviour: derive the next number from the store — `app_store_build_number(api_key:)` on
Apple, the highest existing code on Play — **not from a local or git counter**, which drifts from
what the store has actually seen.

**2. A Play edit is transactional and short-lived.**

*"Edits are transactional and short-lived; one edit cannot be committed twice"*
`[plugin: skills/play-store-publish/SKILL.md]`. Nothing is live until commit succeeds — which is also
the good news: a failed edit before commit changed nothing.

Correct behaviour on failure: **insert a fresh edit and redo the operations.** Never retry an old
edit id. Never assume a partial edit persisted.

**3. `versionCodes` on a `TrackRelease` must list the codes to retain.**

*"must include version codes to retain from previous releases"* — omitting older codes **de-lists**
them `[plugin: skills/play-store-publish/SKILL.md]`. A re-run that forgets the retained list silently
removes installable builds from the track. Nothing errors.

Correct behaviour: read the track's current version codes, then pass them explicitly alongside the new
one. Every time, including on a retry.

**4. `inAppUpdatePriority` cannot be updated once the release is rolled out.**

Integer 0–5, default 0 `[plugin: skills/play-store-publish/SKILL.md]`. Set it on the first write or
accept 0 permanently. If a forced-update prompt matters, halt the rollout and re-create the release —
that decision belongs to a human, and the plugin's own example output flags exactly this.

### State to read before deciding anything

Never infer release state from the transcript. Read it:

```bash
# Play: what is actually on each track, and which codes are retained
python3 skills/play-store-publish/references/upload_aab.py whoami --package "$PKG" --key "$KEY"

# Apple: the highest build number the store has seen for this version
fastlane run app_store_build_number app_identifier:"$BID" version:"$VERSION"

# Local: what the artifact on disk actually claims
keytool -printcert -jarfile app/build/outputs/bundle/release/app-release.aab
/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$APP/Info.plist"
```

A resumed session knows nothing about what the previous one uploaded. Read first, then act.

---

## 2. Irreversible — GATE every one of these

| Action | What cannot be undone | Note |
| :--- | :--- | :--- |
| **Production rollout at any percentage** | Delivered installs. Halting stops *further* delivery; it does not un-deliver | The only real remedy is a higher `versionCode` with the fix |
| **Completing a rollout to 100%** | The staged safety net is gone | `status: "completed"` |
| **Submitting for review** | The submission is queued. A second submission *"can restart the queue rather than replacing the first"* `[plugin: skills/play-store-listing/references/launch-timeline.md]` | Do not re-upload while a release is in review |
| **A consumed build number / `versionCode`** | The number, permanently | §1 |
| **Adding the first build to a TestFlight group** | *"the build gets sent to App Review"* `[plugin: skills/app-store-publish/SKILL.md §2]` `[verified]` there | Internal groups do not trigger it. Prefer internal first |
| **Creating a TestFlight public link** | Anyone with the link can install, up to 10,000 | Externally visible |
| **`match nuke`** | The team's certificates, revoked | Breaks every machine and every app on the team |
| **Adopting `match`** | Requires revoking existing certificates `[plugin: skills/ios-build-sign/SKILL.md]` | A team decision, not a build step |
| **Regenerating the Apple distribution certificate** | Existing profiles that referenced it. A team gets **one** | Blast radius is every app on the team |
| **Deleting or losing a `.p8`** | Single-download; Apple keeps no copy | Revoke + regenerate is the only path |
| **Losing an upload keystore** | Recoverable only via a Play upload-key reset — and *unrecoverable* if the app never enrolled in Play App Signing (*"the app must be republished under a new package name"* `[plugin: skills/android-build-sign/SKILL.md]`) | The most expensive mistake in this document |
| **`keytool -genkeypair` onto an existing path** | The old keystore, if overwritten | Check `-e` on the path first, always |
| **Poster frame after approval** | Requires resubmission `[plugin: skills/store-preview-videos/SKILL.md]` | |
| **Any visibility change** | Content already copied; users already notified | `human-only.md` §8 |
| **`countryTargeting` removal** | Users in the removed country stop getting updates | |
| **Play "delete" of an app / a draft** | Version codes stay consumed even so | Deleting does not free a code |

### The GATE protocol

When the next step is a GATE step, stop before doing it and print exactly this shape:

```
GATE — promote versionCode 143 to production at 10%
Irreversible: yes. Installs delivered cannot be recalled; halting only stops further delivery.
Current state: 143 is on `internal`, status completed. Production is on 141 (100%).
If wrong: the remedy is versionCode 144 with a fix, plus a new review cycle.
Checked first: play-store-listing audit is CLEAR; pre-launch report has no crashes.
Retained codes I will pass: 141, 142, 143.
To proceed, say: "promote 143 to production at 10%".
```

Five facts and one exact approval string. Rules:

- **State the current state you read**, not the state you assume.
- **One approval covers one action.** Approval to upload to TestFlight is not approval to distribute
  externally. Approval to promote at 10% is not approval to complete the rollout.
- **"Ship it" is not approval for a percentage.** Ask for the number.
- **Do not batch GATEs.** Two irreversible actions in one approval means the person approved the one
  they were thinking about.
- **Approval does not persist across a resumed session.** Re-read state and re-ask.
- If a human declines, record it in the output as declined — not as failed, and not silently omitted.

---

## 3. Recovering from a half-finished release

The order to check things in. Each step is read-only.

1. **Is anything actually live?** Play: nothing is live until the edit commits. Apple: nothing is
   distributed until a build is added to a group or a version is released.
2. **Was managed publishing the reason?** If it is on, approved changes wait for a human to press
   Publish — *"the reason a team occasionally believes a release is stuck when it is actually approved
   and waiting for them"* `[plugin: skills/play-store-listing/references/launch-timeline.md]`. Check
   this **before** diagnosing anything as a review delay.
3. **What did the store actually receive?** Read the track state / build list. Do not trust the
   transcript.
4. **Is the build number spent?** If an upload was accepted and then processing rejected it, the
   number is gone and the reason arrives **by email, not in the UI**
   `[plugin: skills/app-store-publish/SKILL.md §4]`. Bump and rebuild.
5. **Is a review in flight?** If yes, stop. Do not upload, do not resubmit — a second submission can
   restart the queue.
6. **Was the edit lost?** Fine. Insert a fresh one.
7. **Only then** decide the next action, and re-GATE it. A half-finished release does not inherit the
   previous approval.

### Failure modes an agent should recognise, not retry

| Symptom | Do not | Do |
| :--- | :--- | :--- |
| Upload rejected, same number retried | Retry | Bump, rebuild, re-upload |
| `403` seconds after creating a service account | Debug the key | Wait a few minutes, retry **once** |
| Build uploaded, never appears | Re-upload | Wait for the processed email; check the export-compliance prompt |
| Edit expired | Re-commit | Fresh edit |
| Signing fails on a headless runner (`errSecInternalComponent`, or a hang) | Raise the timeout | Run the `ci-keychain.md` §2 sequence — the missing line is `security set-key-partition-list` `[plugin: skills/ios-build-sign/SKILL.md]` |
| A track lost older builds after a release | Re-upload them | They were de-listed by an omitted `versionCodes` list — §1 point 3 |

The pattern across all six: **the correct response to a release failure is almost never a retry of the
same call.** Diagnose, then act once.
