# Submission, rollout, and the first 48 hours

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`. Mechanics live in
`../../play-store-publish` and `../../app-store-publish`; this file is the order to do them in and what
to watch afterwards.

**The premise:** neither store lets you un-ship a version. Both let you stop shipping one. Every
decision below follows from that.

## Before you submit anything

Run these in order. The audits come **before** the submission call, not after it — upload succeeds long
before a submission is compliant `[verified: stated by both publish skills]`.

- [ ] `app-store-review` — verdict table with **zero BLOCK** items. One BLOCK means do not submit
- [ ] `play-store-listing` — every section PASS or a consciously accepted WARN
- [ ] Play **pre-launch report** clean of crashes. A crash on a reviewer's device is the single largest
      rejection category `[verified]`
- [ ] Reviewer **demo account** exists, does not expire, and someone has logged in with it today
      `[verified]`
- [ ] App Review notes written — what to tap, what needs which permission and why, how to reach the
      paywall, what is new in this version. Template in `../../app-store-review/references/review-notes.md`
- [ ] Privacy policy and support URLs live and public
- [ ] `mapping.txt` and dSYMs will be uploaded with this build, or crash reports will be unreadable
      exactly when you need them `[verified]`
- [ ] **Managed publishing** state on Play understood. If it is on, an approved release does not go live
      until you press Publish — check this before diagnosing anything as a review delay `[verified]`
- [ ] Someone is named, by name, to watch the first 48 hours

## Rollout, store by store

### Google Play — staged rollout

Start small. Go to production as `status: "inProgress"` with a `userFraction`, not `completed`.

```bash
python3 ../../play-store-publish/references/upload_aab.py promote \
  --package com.example.app --key play-store-key.json \
  --version-code 143 --track production \
  --status inProgress --user-fraction 0.05
```

- `userFraction` is a **double strictly between 0 and 1** — `0.05` is 5%, `5` is an error `[verified]`
- A reasonable ladder for a first release: **5% → 20% → 50% → 100%**, holding at each step until the
  crash-free rate and the vitals are boring. Do not advance on a weekend nobody is watching
- Halt with `status: "halted"`; resume by setting `inProgress` again with a fraction; finish with
  `status: "completed"` `[verified]`
- `versionCodes` on the `TrackRelease` **must include the codes to retain** — omitting older codes
  de-lists them `[verified]`
- `inAppUpdatePriority` (0–5) **cannot be changed once the release is rolled out** `[verified]`. If this
  release needs a forced-update prompt, set it on the first write or accept the default of 0 forever
- `countryTargeting` is **only settable on `inProgress` releases in the production track** `[verified]`
- Google's own advice: do not publish alpha/beta updates more than once daily, production less often
  `[verified]`

Full semantics: `../../play-store-publish/references/tracks-and-rollout.md`.

### App Store — phased release

- The version goes live in full; **phased release** governs how automatic updates reach existing users
  `[verified]`
- Choose **manual** release rather than automatic for a first launch or anything coordinated, so approval
  and going live are separate events you control
- fastlane: `automatic_release: false` is widely used; `phased_release: true` is `[unverified]` as an
  option name — confirm with `fastlane action upload_to_app_store` before relying on it `[verified: the
  publish skill flags this]`
- Driving phased release through the API is `PATCH /v1/appStoreVersionPhasedReleases/{id}`, `[unverified]`
  — resolve the endpoint before calling it `[verified: flagged as unverified by the publish skill]`
- Pausing phased release is `[unverified]` in mechanism; check App Store Connect at the moment you need
  it, not from this file

Full detail: `../../app-store-publish/references/review-submission-api.md`.

### Do not do both stores on the same day

Stagger them. Two simultaneous first releases means two review queues, two rollout ladders, and two sets
of crash reports arriving at one person. Ship the one you are more confident in first, learn from it, and
ship the other two or three days later.

## The first 48 hours

Have this open before the rollout starts, not after the first report arrives.

| Watch | Where | Act when |
| :--- | :--- | :--- |
| Crash-free rate / **Android vitals** | Play Console → Quality | ANR or crash rate moves at all against the previous release |
| Crashes, symbolicated | Play Console (needs `mapping.txt`) / Xcode Organizer or App Store Connect (needs dSYMs) | any new top crash signature |
| Install → open conversion | both consoles | a drop suggests the release is broken on a device class you do not own |
| Reviews and ratings | both stores | a one-star cluster naming one screen is your bug report |
| Support inbox | wherever it is | anything mentioning a version number |
| Rollout percentage itself | both consoles | it is where it should be, and no further |

**Do not advance the rollout because time has passed.** Advance it because the numbers are unremarkable.

## Shipping a fix

Rehearse this **in phase 3, on the shell**, so the first time you do it under pressure is not the first
time. Both paths are forward-only.

**Android**

1. **Halt** the staged rollout: `status: "halted"`. This stops new users receiving it; it does not
   uninstall it from anyone
2. Fix, bump `versionCode` (the halted code is burned for the life of the app `[verified]`), build, sign
3. Upload, and go straight to a **small fraction** again — a hotfix is more likely to be wrong than a
   planned release, not less
4. Keep the previous good `versionCode` in `versionCodes` so it stays installable `[verified]`

**iOS**

1. There is no rollback. Options are to **pause phased release** `[unverified]`, remove the app from
   sale (drastic, and it removes the product page), or ship forward
2. Fix, bump `CURRENT_PROJECT_VERSION`, build, upload, validate, submit
3. Submission goes into the review queue again. **Expedited review** exists for genuine
   severity — the request mechanism and the criteria are in
   `../../app-store-review/references/review-notes.md`. It is a limited-credibility resource; do not
   spend it on a cosmetic bug
4. Meanwhile, get the fix in front of TestFlight testers immediately — internal groups need no review
   `[verified]`

**The asymmetry to plan around:** Android can stop a rollout in seconds and ship a replacement in
hours. iOS cannot stop and its replacement waits on review. That is why the App Store version should be
the one that got the extra day of testing, and why the paywall, the permissions, and anything else with
review exposure should be exercised on TestFlight long before submission.

## After the release

- [ ] Rollout at 100% and the release marked `completed` on Play
- [ ] Post-release audit: run `app-store-review` and `play-store-listing` again against what actually
      shipped, and file the deltas
- [ ] Regenerate screenshots if the UI moved. `store-screenshots` was automated in phase 7 precisely so
      this is a command, not a project
- [ ] Version numbers for the next release already decided by the rule in CI, not by a person
- [ ] Anything you learned in the first 48 hours written into the repo, where the next person will read
      it
- [ ] Calendar reminders that outlive enthusiasm: the Apple Developer Program renewal (an expired
      membership breaks distribution, not just new submissions `[snippet]`), the next Play target-API
      floor, and TestFlight's 90-day build expiry `[verified]`

## What good looks like, six months in

Releases are boring. A release is: merge, tag, watch CI, promote a fraction, watch vitals, promote
again. Nobody touches a keystore, nobody logs into a console to upload anything, nobody discovers a
declaration form, and nobody asks when the Apple account will be verified — because that was answered in
week one, against an app that did nothing at all.
