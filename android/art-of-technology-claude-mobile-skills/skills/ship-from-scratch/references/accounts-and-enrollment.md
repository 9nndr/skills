# Accounts and enrollment — the day-one work with lead time you do not control

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`.

**Nothing in this file was executed.** The authoring environment had no developer accounts, and both
signup flows are behind authentication. Everything about *durations* and *fees* is `[unverified]`.
Treat this file as a checklist of what to start and what to ask, not as a specification of what will
happen.

The one thing to internalise: **these are the only two items on the whole project that no amount of
engineering can accelerate.** Start both on day one, in parallel, before the repo exists.

## Why day one

| If you start enrollment on… | The earliest you can… |
| :--- | :--- |
| Day 1 | discover a verification problem on day 3, with a blank shell and no deadline |
| Month 3, "when the app is nearly done" | discover the same problem with a finished app, a marketing date, and a stakeholder |

The failure mode is not the wait. The failure mode is finding out that the wait exists at the moment
you have already promised a date.

## Apple Developer Program

Entry point: `developer.apple.com/programs` — enroll there, not from inside Xcode.

**Individual vs Organization.** Decide before starting; changing later is a migration, not a setting.

| | Individual / sole proprietor | Organization |
| :--- | :--- | :--- |
| Seller name on the store | your legal personal name `[snippet]` | the entity's legal name `[snippet]` |
| Extra requirement | none beyond identity verification | a **D-U-N-S number** for the legal entity `[snippet]`, plus evidence of authority to bind it `[snippet]` |
| Team members | you only | multiple users with roles |
| Lead time | shorter `[unverified]` | longer — D-U-N-S lookup or request is its own step `[unverified]` |

D-U-N-S numbers are issued by Dun & Bradstreet, free for this purpose, and many companies already
have one without knowing `[snippet]`. Apple runs a lookup tool for it. **If the user has a company and
has not enrolled yet, check for an existing D-U-N-S on day one** — requesting a new one is the single
most common reason an Apple enrollment sits for a week.

What you cannot do until enrollment completes:

- register a bundle id in the Developer Portal
- create a distribution certificate, so no signed `.ipa`
- create an App Store Connect app record
- create an App Store Connect API key

Which is to say: **phases 2, 3, and 4 all queue behind this.**

What you *can* do meanwhile: write the app shell, write the CI workflows, write the
`ExportOptions.plist`, and decide the bundle id. See `blank-app-proof.md`.

**Fees** are `[unverified]` and deliberately not quoted here. Read the current figure off
`developer.apple.com/programs` at the moment of enrollment. The programme is a recurring annual
membership, and **an expired membership breaks distribution, not just new submissions** `[snippet]` —
put the renewal date in a calendar owned by more than one person.

### Roles to grant before you need them

Once enrolled, in App Store Connect → Users and Access:

- The person who will run CI needs to be able to create a **team-scoped** App Store Connect API key.
  Individual-scoped keys cannot use the Provisioning endpoints, Sales and Finance, or `notarytool`
  `[verified]`.
- The uploader identity needs Account Holder, Admin, App Manager, or Developer `[verified]`.
- More than one human should hold Account Holder-adjacent access. A single Account Holder on holiday
  is a release outage.

Key creation mechanics, search paths, and every environment variable name each tool reads:
`../../app-store-publish/references/asc-api-key.md`.

## Google Play Console

Entry point: `play.google.com/console` → create a developer account.

**Personal vs Organisation.** This is the highest-leverage decision on the whole project, because of
the closed-testing requirement.

| | Personal | Organisation |
| :--- | :--- | :--- |
| Closed-testing requirement before production access | applies to accounts created after **November 2023** `[snippet]` | **exempt** `[snippet]` |
| Verification | personal identity verification `[snippet]` | organisation verification, typically including a D-U-N-S number `[snippet]` |
| Effect on the schedule | adds roughly **three weeks minimum** to production `[snippet]` | none beyond verification |

**Raise this before the user registers.** It is not recoverable by changing a setting: a developer
account's type is bound to the identity that registered it, and moving an app between developer
accounts is a transfer process, not a toggle `[snippet]`.

Full detail on the requirement — the 20 → 12 tester reduction in December 2024, that the 14-day clock
starts on tester **opt-in** and not on upload, that "continuously opted in" means losing testers can
reset it, and that emulators and duplicate accounts do not count — is in
`../../play-store-listing/references/launch-timeline.md`. It is `[snippet]` throughout: Play Console
Help article 14151465 was unreachable during this plugin's research.

**The authoritative answer for a specific account is the Play Console Dashboard**, which displays the
requirement and live progress. Check there. Do not reason from policy text, and do not reason from
this file.

**Registration fee** is a one-time charge, `[unverified]` as to amount — read it off the signup flow.

### The service account is a separate step, in Google Cloud

Play Console access is not enough to upload. You also need, in a Google Cloud project:

1. the **Google Play Android Developer API** enabled
2. a **service account** with a downloaded JSON key
3. that service account's `…iam.gserviceaccount.com` email **invited in Play Console** under Users and
   permissions, with app-level access and release permissions

Grants take minutes to propagate; a brand-new service account 401s or 403s at first `[verified]`.
Verify before doing anything else:

```bash
fastlane run validate_play_store_json_key json_key:fastlane/play-store-key.json
```

Every downstream error is misleading until that passes `[verified]`. Full walkthrough and the
permission-propagation failure modes: `../../play-store-publish/references/service-account.md`.

## What to ask the user on day one

Ask all of it at once. Each answer unblocks something, and a half-answered set stalls the whole week.

1. Is there a legal entity, and do you want the store listings to show it as the seller? (→
   Organization / Organisation on both stores.)
2. Does that entity already have a **D-U-N-S number**? (→ if not, request it today.)
3. **Have you already registered a Google Play developer account, and is it personal?** (→ if yes and
   personal, the closed-testing window may already be on the critical path; if no, register as an
   organisation.)
4. Do you have an Apple Developer Program membership already, and is it current? (→ an expired one
   looks like an enrollment problem but is a renewal problem.)
5. Who is the Account Holder / owner going to be, and who is the backup?
6. Do you have a **Mac or a macOS CI runner**? (→ there is no Linux path to a signed `.ipa`
   `[verified]`.)
7. What is the public **support URL** and **privacy policy URL** going to be? Both store records need
   them, and both need to be live before submission.

## Blocking chain, in one picture

```
Apple enrollment ─┬─> bundle id registered ─> distribution cert ─> signed .ipa ─┐
                  └─> ASC app record ─────────────────────────────> upload ─────┴─> TestFlight
Play registration ──> Play app record ─┐
Google Cloud SA ──────────────────────┴─> upload ─> internal track ─> (closed test window?) ─> production
```

Everything to the right of the two account nodes is engineering work you control. Everything at those
two nodes is waiting on a human at a vendor. That asymmetry is the entire argument for phase 1.
