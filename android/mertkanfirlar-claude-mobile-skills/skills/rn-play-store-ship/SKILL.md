---
name: rn-play-store-ship
description: Take a signed React Native Android build all the way through Google Play — store listing, data safety form, content rating, testing tracks, and the review traps that cause rejection. Use when the user is publishing an RN app to the Play Store or hit a Play review rejection.
---

# Shipping to Google Play

Having a signed `.aab` is half the job. This skill covers the Play Console side, where apps get rejected or stuck.

## Release tracks — use them in order

1. **Internal testing** — instant, up to 100 testers, no review. Always smoke-test here first.
2. **Closed testing** — required: Google now wants ~12–14 days of closed testing with real testers before a *new personal developer account* can go to production.
3. **Open testing** — public opt-in beta.
4. **Production** — full rollout. Use **staged rollout** (start 10–20%) so you can halt a bad release.

## The forms that block you

- **Data safety**: declare every piece of data you collect. AdMob counts as collecting advertising ID + usage data — declare it or get rejected.
- **Content rating**: fill the questionnaire; wrong answers = removal later.
- **Target API level**: Play enforces a recent `targetSdkVersion`. An old one blocks the upload outright.
- **App access**: if anything is behind login, provide test credentials or reviewers reject for "couldn't access".

## Common rejection reasons (and fixes)

| Rejection | Fix |
|---|---|
| "Ads policy — unexpected ads" | no ads on launch, no overlapping clickable UI, frequency-cap interstitials |
| "Broken functionality" | reviewer hit a crash — test the **release** build on a real device, not just emulator/debug |
| "Data safety incomplete" | declare advertising ID + any analytics/crash SDK |
| "Impersonation / IP" | app name/icon too close to an existing brand — rename |
| Stuck "in review" for days | normal for new accounts; don't resubmit (resets the queue) |

## Listing assets you must have

- App icon 512×512
- Feature graphic 1024×500
- At least 2 phone screenshots (1080×1920 works)
- Short (80 char) + full (4000 char) description — **put your main keyword in the title** for ASO

## Pre-submit checklist

- [ ] `.aab` signed with the release/upload key (not debug)
- [ ] `versionCode` bumped
- [ ] Data safety + content rating + target API all green
- [ ] Release build tested on a physical device
- [ ] Staged rollout enabled
