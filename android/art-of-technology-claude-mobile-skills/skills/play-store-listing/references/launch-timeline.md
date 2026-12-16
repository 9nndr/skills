# Launch timeline: testing requirements, pre-launch report, review

Research date: 2026-08-05. Play Console Help article 14151465 was CONNECT-blocked. **The
12-testers / 14-days rule below is `[snippet]` — unverified.** It gates the entire launch
schedule, so verify it before committing to a date. The Play Console **Dashboard** shows the
requirement and live progress for your specific account, which is both authoritative and
easier than reading the policy.

## New personal developer accounts: the closed-testing requirement

`[snippet]`, corroborated across multiple search results but not read from Google:

- Applies to **personal (individual)** developer accounts created after the policy took effect
  (**November 2023**). **Organisation accounts are exempt.**
- Original requirement was **20 testers for 14 days**; **reduced to 12 testers in December 2024**.
- Current rule: run a **closed test** with **at least 12 testers continuously opted in for at
  least 14 days**, then apply for **production access** on the Play Console Dashboard.
- The 14-day clock starts only after the release is **approved** and at least 12 testers have
  **opted in**. It does not start at upload.
- Testers must be real Google accounts on real devices. Emulators, bots, and duplicate accounts
  do not count, and Google does check.
- Losing testers mid-window can reset the clock — "continuously opted in" is the operative
  phrase.

**Planning consequence.** For a brand-new personal account, budget **three weeks minimum** before
production is even possible, and more if the closed-test release itself needs a review cycle
first. Never promise same-day publishing to someone on a new personal account.

If the user has a choice, an **organisation** developer account avoids this entirely — worth
raising before they register.

### Running the closed test

Uploading is the `play-store-publish` skill's job; its helper script lives at
`skills/play-store-publish/references/upload_aab.py` in this plugin. From the plugin root:

```bash
# upload to the default closed track
python3 skills/play-store-publish/references/upload_aab.py upload \
  --package com.example.app --key play-store-key.json \
  --aab app/build/outputs/bundle/release/app-release.aab \
  --track alpha --status completed
```

Then in Play Console → Testing → Closed testing, add testers by email list or Google Group and
send them the opt-in URL. Track opt-ins on the Dashboard, not by asking people.

The tester list can also be managed via the API:

```
PUT /androidpublisher/v3/applications/{packageName}/edits/{editId}/testers/{track}
```

`[verified: androidpublisher:v3 discovery document]`

## Pre-launch report

- Runs **automatically** on app bundles uploaded to **closed** and **open** testing tracks
  `[snippet]`; in practice it also runs for internal testing `[unverified]`.
- Crawls the app on a set of **physical Firebase Test Lab devices** across Android versions.
- Reports: crashes, performance issues, accessibility findings, and security vulnerabilities.
- Find it at Play Console → Test and release → **Pre-launch report**.

How to get value from it:

- **Give it credentials.** Pre-launch report → Settings lets you supply a test account and a
  script for the login flow. Without that, the crawler stalls at your login wall and the report
  is worthless.
- Read the **crash** section first, then **stability**, then **accessibility**. Accessibility
  findings (small touch targets, low contrast, missing labels) are cheap to fix and are also
  what a human reviewer notices.
- The security section flags things like exposed backup, cleartext traffic, and vulnerable
  dependency versions.
- Screenshots from the crawl show you what the app looks like on devices you do not own. Scan
  them for layout breakage before a wide rollout.

Treat a pre-launch report with crashes as a hard stop. A crash on the reviewer's device is the
single largest rejection category.

## Review timeline

All `[unverified]` — Google publishes no SLA and the numbers move:

| Situation | Typical behaviour |
|---|---|
| Established app, routine update | Hours to a couple of days; sometimes near-instant on testing tracks |
| First release of a new app | Longer — days, occasionally over a week |
| New developer account's first app | Longest; account verification runs in parallel |
| Policy-sensitive changes (permissions, target audience, financial/health features) | Additional review, days to weeks |
| Restricted permission declaration | Weeks; can be denied |
| After a rejection | Resubmission goes back into the queue |

Behavioural notes:

- **Do not re-upload while a release is in review.** A second submission can restart the queue
  rather than replacing the first.
- Testing-track releases review faster than production, which is a reason to stage rather than
  going straight to production.
- Review time is not the same as rollout time. An approved staged rollout still reaches users
  gradually.

## Managed publishing

If **Managed publishing** is on (Play Console → Publishing overview), approved changes **do not
go live** until you press *Publish*. This is the correct setting for coordinated launches — and
also the reason a team occasionally believes a release is stuck when it is actually approved and
waiting for them.

Check it before diagnosing anything else as a review delay.

## A realistic schedule

For a new app on a new personal account:

| Day | Activity |
|---|---|
| 0 | Register the developer account; identity verification begins |
| 0–3 | Complete every App content declaration; build the listing |
| 3 | Upload to closed testing; wait for approval |
| 4–5 | Closed test approved; recruit and confirm ≥ 12 tester opt-ins |
| 5–19 | **14-day continuous testing window** — do not let the tester count drop |
| 19 | Apply for production access on the Dashboard |
| 19–26 | Production access review |
| 26 | Submit to production; review |
| 28+ | Staged rollout begins at 5% |

For an established app on an established account, that collapses to: upload, review in hours to
a day, staged rollout over a week.

## Before you press publish

- [ ] Every App content declaration complete (`references/app-content.md`)
- [ ] Pre-launch report clean of crashes
- [ ] Demo account credentials supplied if there is a login wall
- [ ] Managed publishing state understood
- [ ] Rollout plan agreed — start at 5%, not 100%
- [ ] Someone is actually watching Android vitals for the next 48 hours
