# Rejections to preempt

## Provenance — read this before quoting the list

Apple's dedicated common-rejections page (`https://developer.apple.com/app-store/review/rejections/`)
**returned no readable body to any fetch method attempted on 2026-08-05.** The list below is
therefore `[unverified]` as a ranking: it is assembled from experience, then cross-checked row by row
against guideline text that **is** `[verified]`.

So:

- **The guideline number on each row is verified.** Those came from
  `https://developer.apple.com/app-store/review/guidelines/`, read that day.
- **The ordering, the row set, and any implication that these are "the most common" rejections are
  not.** No Apple statistics back them.

Present this to a user as a checklist. Never as Apple's published data, and never with a percentage
attached.

---

## The list

| # | Rejection | Guideline | Preempt it by |
|---|---|---|---|
| 1 | Crashes or bugs on the reviewer's device | 2.1 | Running the **exact archived build** on a physical device, not the simulator. Test a cold install, airplane mode, and a denied-permission path |
| 2 | Broken or missing demo account, or the backend is down during review | 2.1 | A non-expiring demo account in the Sign-in required fields; keeping staging alive through the review window; SSO credentials included |
| 3 | Placeholder content, lorem ipsum, dead links, "coming soon" | 2.1 | The placeholder grep in the skill's section 1; verifying every URL in the metadata resolves |
| 4 | Screenshots showing a login or splash screen, or not matching the current app | 2.3.3 / 2.3 | Regenerating the set with `store-screenshots` every time the UI changes; showing the app **in use** |
| 5 | Metadata mentions features that do not exist, or other platforms ("also on Android") | 2.3.1 / 2.3.10 | Stripping unshipped features and every other-platform reference from the description |
| 6 | Generic "What's New" on a feature release | 2.3.12 | Describing the change specifically. Generic text is only allowed for pure bug-fix/security/perf releases |
| 7 | Digital goods sold outside IAP | 3.1.1 | Routing every digital unlock through StoreKit. No license keys, QR codes, or crypto as unlock mechanisms |
| 8 | Subscription terms not disclosed, or no Restore Purchases | 3.1.1 / 3.1.2 | Price, duration, auto-renew terms, Terms of Use and privacy policy links on the paywall, plus a visible Restore control |
| 9 | Minimum functionality — a webview wrapper or thin aggregator | 4.2 / 4.2.2 | Adding native capability the website cannot provide, and naming it in Review Notes |
| 10 | Template or whitelabel apps submitted by an agency for clients | 4.2.6 | The client submitting from their own account, or consolidating into one binary |
| 11 | Sign in with Apple missing where a third-party SSO is offered | 4.8 | Adding Sign in with Apple, or confirming the app falls within an exception |
| 12 | No in-app account deletion where account creation exists | 5.1.1(v) | Shipping a delete-account flow that actually deletes server-side data |
| 13 | Login required for functionality unrelated to accounts | 5.1.1 | Allowing use without login for everything that is not account-based |
| 14 | Missing privacy policy URL, or one that 404s | 5.1.1 | Publishing it, linking it in App Store Connect **and** in the app, and checking it loads |
| 15 | App Privacy answers contradict observed network or SDK behaviour | 5.1.1 / 2.3 | Auditing every SDK's collection and re-answering the questionnaire. Answers can be updated without a submission |
| 16 | Tracking without an ATT prompt, or a missing `NSUserTrackingUsageDescription` | 5.1.2 | Calling ATT before any tracking; adding the purpose string (its absence can crash the app on first launch) |
| 17 | Vague or missing permission purpose strings | 5.1.1 | A specific, user-facing string for every permission the binary can request |
| 18 | Content gated behind enabling push, location, or tracking | 5.1.2 | Removing the gate. This is explicitly prohibited, not merely discouraged |
| 19 | Missing or incomplete `PrivacyInfo.xcprivacy`, or a listed SDK with no manifest and signature | 5.1.1 + upload validation | Adding the manifest with approved reason codes; upgrading the SDKs. Enforced at upload since 2024-05-01 |
| 20 | User-generated content with no reporting, blocking, or moderation | 1.2 | Filtering, report-content, block-user, and a published contact method |
| 21 | Spam or duplicate apps from one developer | 4.3 | Consolidating into a single app |
| 22 | Age rating inconsistent with content, or 4+-inappropriate marketing assets | 2.3.6 / 2.3.8 | Re-answering the questionnaire; sanitizing icon, screenshots, and previews to 4+ |
| 23 | Regulated-industry app submitted by an individual rather than the licensed entity | 5.1.1 | Transferring to the company account **before** submitting — this cannot be fixed on appeal |
| 24 | iPad build that is an unadapted iPhone layout, or missing iPad screenshots | 2.1 / 4.0 | Fixing the layout, or setting `TARGETED_DEVICE_FAMILY = 1` to drop iPad |
| 25 | Private API or undocumented behaviour | 2.5.1 | Removing it |
| 26 | Beta, demo, or trial language in a public submission | 2.2 | Shipping it on TestFlight instead |

---

## The cheap sweep

If time is short, these five catch the most rework, and all five are checkable in minutes:

1. **Demo account** — log in from a clean device on an outside network, today (#2).
2. **Purpose strings** — the grep pair in the skill's section 1 (#17, and a crash risk).
3. **Privacy manifest** — present, with a code for every required-reason API in use (#19).
4. **Account deletion** — exists in-app if account creation does (#12).
5. **Screenshots** — current UI, app in use, right pixel sizes, no alpha (#4).

---

## After a rejection

- Read the resolution centre message literally. The guideline number tells you which section of
  `guidelines.md` applies; the reviewer's prose tells you what they saw.
- Distinguish "they misunderstood" from "they are right". For the first, reply in App Store Connect
  with the specific screen and steps. For the second, fix it and state in Review Notes what changed.
- **A rejection does not consume the build.** You can usually resubmit the same binary with corrected
  metadata or notes — but if the fix is in code, the build number must increase (see
  `app-store-publish`).
- Re-run this whole skill after fixing. Rejections cluster: the reviewer stopped at the first
  problem, and there is often a second one behind it.
