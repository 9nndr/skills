---
name: ship-release
description: The production path — audit, build, sign, upload, and submit for review, including the staged and phased rollout decision. Refuses to proceed on a BLOCK from the submission audit, and stops for explicit approval before every irreversible step. The rollout percentage is always a human decision.
when_to_use: Use for "ship to production", "release to the App Store", "submit for review", "promote to production", "staged rollout", "go live", or any request that moves a build toward real users.
argument-hint: "[ios|android|both] [rollout-percent]"
arguments: platform rollout
allowed-tools: Read Grep Glob
---

The production release path. It is deliberately the slowest command in this plugin: almost every step
is irreversible, and the failure mode is not a broken build, it is real users on a broken version.

Platform: `$platform` if given, otherwise detect. Requested rollout: `$rollout` if given — treated as a
**proposal to confirm**, never as approval.

**Read `skills/release-automation/SKILL.md` and
`skills/release-automation/references/idempotency.md` §2 before the first action.** Every GATE in this command is in that list.

## Preconditions — all of them, no exceptions

1. **The audit is CLEAR or has only accepted RISKs.** Run `/mobile-release:preflight` first. **A single
   BLOCK means do not submit.** If the user says ship anyway, name the BLOCK, name the guideline or
   policy, state the likely outcome, and require an explicit override for that specific item.
2. **A beta of this exact build has been through internal testing.** Not a similar build. If nothing
   has, say so — this is the cheapest thing to fix and the most expensive to skip.
3. **Credentials verified**, not merely present —
   `skills/release-automation/references/credentials.md` §3. Play production also needs the *Release to
   production* grant, which is a **separate** Console permission from testing tracks.
4. **Every blocking compliance form is complete.** All HUMAN, none checkable from here for Play:
   Data safety, IARC content rating, ads declaration, target audience, privacy policy URL, plus any
   conditional form. Apple: App Privacy answers, age rating, and a **non-expiring** reviewer demo
   account in the Sign-in required fields. Ask; do not assume.
5. **No review currently in flight.** A second submission can restart the queue rather than replacing
   the first. If one is in flight, stop.
6. **Managed publishing state known** (Play). If it is on, an approved release will not go live until a
   human presses Publish — and that is the most common cause of a release that looks stuck.
7. **A person is available to watch vitals for 48 hours.** A staged rollout with nobody watching is a
   full rollout with extra steps.
8. **New personal Play account?** Production may be gated behind the closed-test requirement (12
   testers, 14 continuous days, `[snippet]`). Check the Play Console Dashboard, which shows the
   requirement and live progress.

## What it changes

Irreversibly. In the world, not just on disk: a build submitted for review · a version released to real
users · a consumed build number · a `versionCode` live on a production track · store metadata
overwritten if `deliver` is used.

## Steps

### 1. Audit, and honour the verdict

`/mobile-release:preflight`. Then read the result out loud, including RISKs. Do not summarise a BLOCK
into a warning.

### 2. Confirm the release shape — before building

Get all of this agreed in one exchange rather than four:

- **Release method** (Apple) — manual (you press Release), automatic on approval, or automatic on a
  date.
- **Phased release** (Apple) — on or off. The mechanism exists; this plugin marks its exact percentage
  schedule and its interaction with manual release `[unverified]`. **Do not promise a rollout curve** —
  confirm it in App Store Connect.
- **Rollout fraction** (Play) — a double between 0 and 1 exclusive. `0.1` is 10%, not `10`. Propose
  5–10%. Never 100% on a first production release of a version.
- **`inAppUpdatePriority`** (Play, 0–5) — **cannot be changed once the release is rolled out.** Set it
  on the first write or accept 0 permanently. If a forced-update prompt might matter, decide now.
- **Retained `versionCodes`** — read the track's current codes and pass them explicitly. Omitting them
  de-lists working builds, silently.
- **What's New** — required for every version update, and generic text on a feature release is a 2.3.12
  rejection. Write it specifically.

### 3. Build, sign, verify

`ios-build-sign` / `android-build-sign`, build number derived from the store. Same evidence bar as a
beta: the `Authority=` line, the certificate fingerprint. Keep mapping, symbols, and dSYMs.

### 4. Validate, then upload

`altool --validate-app` first — no build number consumed. Then upload, wait for processing, and upload
mapping and symbols in the same Play edit as the bundle.

### 5. GATE — submit for review

Stop. Print the GATE block from `skills/release-automation/references/idempotency.md` §2: what you are
about to do, that it is irreversible, the state you actually read, the remedy if wrong, and the exact
approval string. Then wait.

Apple: the review-submission endpoints are **poorly verified** in this plugin — only
`POST /v1/buildUploads` is `[verified]`; the rest are plausible path names. Resolve each before calling
it (`skills/app-store-publish/references/review-submission-api.md`), or use `fastlane deliver`, whose blast
radius on metadata you must state before running it.

Play: `changesNotSentForReview` may be required when Console changes are pending; the release may then
need submitting from the Console — a HUMAN step.

### 6. GATE — the rollout

A separate approval. Approval to submit is **not** approval to roll out, and approval at 10% is not
approval to complete.

- Play staged: `status: "inProgress"` + `userFraction`. Halt with `status: "halted"`; resume by setting
  `inProgress` again; finish with `"completed"`.
- Apple phased: enable it and let it run, or release manually.
- **Halting stops further delivery. It does not un-deliver.** The only real remedy for a bad production
  release is a higher build number with the fix and another review cycle. Say this before the approval,
  not after.

### 7. Hand over what remains

Pressing Publish under managed publishing, the production-access application, and any expedited-review
request are HUMAN. Give the click path.

### 8. Say who is watching

Name the person and the window. "Someone is actually watching Android vitals for the next 48 hours" is
a checklist item in this plugin, not a pleasantry.

## Where it stops

- On a BLOCK, before building.
- At the submit GATE, and again at the rollout GATE. Two approvals, two decisions.
- Before completing a rollout to 100% — always a separate, explicit decision.
- Before any visibility or country-availability change.
- Before re-submitting anything while a review is in flight.
- After the first failure, without retrying.

## Explicitly out of scope

Making a repository public. Changing app availability or territories. Un-listing or listing. Flipping a
Play app from draft. Deleting a release. These are disclosure decisions and belong to a person even
when a CLI exists — `skills/release-automation/references/human-only.md` §8.

## Output

```
### Production release — com.example.notes 2.7.0 (143)

Audit: CLEAR (2 accepted RISKs — no iPad screenshots; no in-app account deletion, tracked in #418)
Beta:  build 143 on TestFlight internal 4 days, 9 testers, no crash reports
Build: Apple Distribution: Example Ltd (ABCDE12345) · upload cert 3A:1F:…:C9:2E
Upload: iOS accepted, processed 6 min · Play edit 0771… committed to `production` draft

GATE 1 — submit 2.7.0 for App Review          APPROVED by user, 2026-08-06 11:04
GATE 2 — Play production rollout at 10%       APPROVED by user, 2026-08-06 11:06
  Retained codes passed: 141, 142, 143
  inAppUpdatePriority: 2 (set on first write — unchangeable now)

State: iOS "Waiting for Review". Play `production` inProgress at 10%.

Yours: managed publishing is ON — the Play release will not go live until you press Publish
       (Play Console → Publishing overview).
Watching: Deniz, Android vitals + Crashlytics, through 2026-08-08.
Not done: rollout not completed to 100%. That is a separate decision — ask when ready.
```
