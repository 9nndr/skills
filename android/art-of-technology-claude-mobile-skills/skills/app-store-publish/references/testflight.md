# TestFlight

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

Sources for everything marked `[verified]` here:
`https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/`,
`.../add-internal-testers/`, `.../invite-external-testers/`.

---

## The numbers

| Fact | Value | Confidence |
|---|---|---|
| Build test window | "You can test a build for up to **90 days**." / "Your build becomes unavailable for testers after 90 days." | `[verified]` |
| Internal testers | **up to 100** App Store Connect users with access to your content | `[verified]` |
| Internal tester window | "Internal testers can download and test all builds for 90 days." | `[verified]` |
| External testers | **up to 10,000 people per app** | `[verified]` |
| Public link cap | settable to any number **between 1 and 10,000** | `[verified]` |
| Devices per tester | 30 | `[unverified]` |
| A tester may belong to several groups | yes | `[unverified]` |

The 90 days runs from the build's upload, not from when a tester installs. Plan a long beta as a
sequence of builds, not one build kept alive.

---

## Internal vs external

**Internal testers** are App Store Connect users on your team who already have access to the app's
content. Up to 100 `[verified]`. No Beta App Review. Builds appear as soon as processing finishes.

**External testers** are anyone else — by email invitation or by public link. Up to 10,000 per app
`[verified]`. Reaching them requires Beta App Review for the first build added to a group.

**Internal-only builds:** a build uploaded as *TestFlight Internal Only* from Xcode or Xcode Cloud
is flagged internal and **can only be added to internal tester groups** `[verified]`. There is no
way to promote it later; upload a normal build instead.

**Managed Apple Accounts created in reserved domains cannot be used to test builds** `[verified]`.
This surprises enterprise teams whose entire staff has such an account.

---

## Groups

- Create groups and assign specific builds to them `[verified]`.
- **You must create an internal group before you can start external testing** `[verified]`.
- Public links are configured per group: "Open to Anyone" or "Filter by Criteria" (by device or
  platform) `[verified]`.
- **Anyone can share a public link** `[verified]` — treat it as public, because it is. If the beta
  must stay confidential, use email invitations.

---

## What triggers Beta App Review

Verbatim `[verified]`:

> If you invite external testers, your beta build may require review. **When you add the first build
> of your app to a group, the build gets sent to App Review.**

Consequences worth planning around:

- The trigger is **per group**, on that group's first build. Creating a new external group for a
  build that has already been reviewed re-enters review.
- Internal distribution needs no Beta App Review `[unverified — inferred from the above, not stated
  in those words]`.
- Guideline 2.2 `[verified: App Review Guidelines]`: "Significant updates to a beta build should be
  submitted to TestFlight App Review before distribution."
- Beta App Review checks the same demo-account and completeness ground as App Review. Fill
  `beta_app_review_info` (contact, demo account, notes) at upload rather than answering later in the
  UI.

---

## Test Information

The tester-facing text, all `[verified]` as fields:

| Field | Scope | Purpose |
|---|---|---|
| Beta App Description | App | What the app is, shown to every tester |
| What to Test | **Build** | What changed and what you want exercised in this build |
| Feedback Email | App | Where TestFlight feedback is sent |
| Beta App Review Notes / demo account | App | What the reviewer needs to get in |
| Screenshot | App | Optional, must be approved |
| App Category | App | — |

In fastlane, "What to Test" is pilot's **`changelog`** (`PILOT_CHANGELOG`) `[verified: option
name]`. It is per-build: set it on every upload, or testers see the previous build's text.

Write it for a tester, not for a changelog file:

```
Sync now runs in the background. Please:
  1. Create a note offline (airplane mode), then reconnect.
  2. Confirm it appears on a second device within a minute.
Known issue: the sync indicator can stay spinning after a conflict. Report if you see it.
```

---

## Export compliance

Export compliance information **may be required for beta builds** `[verified]`. An unanswered
compliance question holds a build in a state where it has processed but testers cannot install it.

Answer it up front:

- Info.plist: `ITSAppUsesNonExemptEncryption`. `NO` if the app uses only standard HTTPS
  (URLSession/TLS), which is exempt. `YES` requires CCATS/ERN documentation.
- pilot: `uses_non_exempt_encryption: false` `[verified: option name]`.

Both are the same answer expressed twice. Setting the Info.plist key means no tool ever has to ask.

---

## Rules from the App Review Guidelines

`[verified: https://developer.apple.com/app-store/review/guidelines/]`, guideline 2.2:

- "Demos, betas, and trial versions of your app don't belong on the App Store — use TestFlight
  instead."
- TestFlight builds "are intended for public distribution and must comply with the App Review
  Guidelines".
- **"You cannot compensate testers"**, including through crowd-sourced funding rewards.

That last one is a real trap for teams who pay usability participants. Paid research needs a
different distribution route.

---

## Lifecycle notes

- **After the App Store release:** if you do not expire the build, invited testers keep testing it
  even once the app is live `[verified]`. Expire deliberately — a stale beta build shipping a bug
  you already fixed generates support noise.
- `expire_previous_builds: true` in pilot expires older builds at upload `[verified: option name]`.
  Convenient, and immediate for anyone mid-session.
- Builds are addressed by version + build number, and the build number must be unique and increasing
  within a version `[unverified]`.

---

## Adjacent skill

If the user has the `asc` companion pack installed, `asc-testflight-orchestration` covers group and
tester management through the unofficial `asc` CLI — useful when the work is tester administration
rather than uploading.
