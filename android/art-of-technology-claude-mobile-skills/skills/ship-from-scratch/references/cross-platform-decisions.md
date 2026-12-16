# Cross-platform decisions — the expanded table

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`. Every `[verified]` row is
carried forward from a sibling skill in this plugin that names its own primary source and research
date; when this file and that sibling disagree, the sibling wins.

The summary table in `../SKILL.md` says what differs. This one adds the column that matters when
someone wants to revisit a decision: **what it costs to change after launch.**

## Accounts and identity

| | App Store | Google Play | Cost of changing later |
| :--- | :--- | :--- | :--- |
| Account type | Individual or Organization; Organization needs a D-U-N-S `[snippet]` | Personal or Organisation; personal accounts created after Nov 2023 face the closed-testing requirement, organisation accounts are exempt `[snippet]` | **Very high.** Re-registration, re-verification, and an app transfer or a republish under a new developer identity |
| Verification lead time | days, sometimes longer `[unverified]` | days `[unverified]` | n/a — but starting late costs exactly the delay you did not budget |
| Seller name shown to users | the enrolled individual or entity `[snippet]` | the developer account name | Account change or app transfer |
| App identity | bundle id, registered in the Developer Portal; **explicit (non-wildcard) if the app has IAP or push** `[verified]` | `applicationId` in `defaultConfig` | **Permanent.** New app record, new listing, no upgrade path for installed users. See `identifiers.md` |
| Free vs paid | price set per version, changeable | set at app creation; a paid app can go free, a free app **cannot** later become paid `[snippet]` | On Play: a new app record. Use IAP instead |

## Build and signing

| | App Store | Google Play | Cost of changing later |
| :--- | :--- | :--- | :--- |
| Artifact | `.ipa` signed with an **Apple Distribution** identity `[verified]` | **`.aab`** — mandatory for new apps since August 2021, TV apps since June 2023 `[verified]` | Low; the AAB is not optional so there is no decision to revisit |
| Signing key custody | you hold the distribution certificate and the `.p8`; **Apple keeps no copy of the `.p8`** `[verified]` | Google holds the **app signing key** under Play App Signing; you hold only the **upload key**, which is resettable `[verified]` | Losing the `.p8` means creating a new key. Losing an Android app signing key on an app **not** enrolled in Play App Signing is unrecoverable — republish under a new package name `[verified]` |
| Host requirement | **macOS with Xcode. No Linux, Docker, or WSL path** `[verified]` | any JDK 17+ host | High if you built the org around Linux CI. Decide in phase 2 |
| Signing sharing across machines | `fastlane match`, but adopting it **requires revoking your existing certificates** `[verified]` | just distribute the keystore secret | Adopting `match` later invalidates every developer's local setup at once |
| Target/min OS floor | deployment target, your choice | **Play enforces a target API floor**: from **2026-08-31**, API 36 phone/tablet, 35 Wear/Automotive, 34 TV/XR; per-app extension to 2026-11-01 available `[verified]` | Raising a minimum drops installed users; missing Play's floor blocks uploads outright |

## Versioning

| | App Store | Google Play |
| :--- | :--- | :--- |
| User-visible | `MARKETING_VERSION` / `CFBundleShortVersionString` `[verified]` | `versionName` `[verified]` |
| Ordering | `CURRENT_PROJECT_VERSION` / `CFBundleVersion`, strictly higher than every build uploaded for that marketing version `[verified]` | `versionCode`, a strictly increasing integer `[verified]` |
| Reuse | a build number, once uploaded, is spent — a re-upload at the same number cannot succeed `[verified]` | a `versionCode` is burned **on any track, including internal, including releases later deleted, halted, or rolled back**, for the life of the app `[verified]` |
| Where it should live | a rule in CI | a rule in CI |

**Cost of getting this wrong:** you cannot reclaim a number. There is no remedy other than moving
forward, so the only safe scheme is monotonic and generated. Details:
`../../ios-build-sign/references/versioning.md`, `../../android-build-sign/references/versioning.md`.

## Test distribution

| | App Store | Google Play | Notes |
| :--- | :--- | :--- | :--- |
| Channel | TestFlight | `internal` → `alpha` (closed) → `beta` (open) → `production` `[verified]` | Track names as the API and `supply` use them |
| Fast, no review | **internal** TestFlight groups `[verified]` | `internal` track — smallest tester list, fastest propagation `[verified]` | This is the phase 3 target on both stores |
| Triggers a review | **external** TestFlight groups → **Beta App Review** `[verified]` | promotion to a public track → full review | Budget a day for Beta App Review on a first external build `[verified]` |
| Build expiry | TestFlight builds expire after 90 days `[verified]` | no expiry | An expired TestFlight build looks like a broken pipeline |
| Automated crawl | none | **Pre-launch report** runs automatically on bundles uploaded to closed and open testing, on physical Firebase Test Lab devices `[snippet]` | Give it credentials or it stalls at your login wall `[snippet]` |
| First-release constraint | Beta App Review, then full App Review for the first version | Play accepts **only `draft` releases until the app has had a live release** `[verified]`; new personal accounts additionally face the closed-testing window | The Play constraint surprises people mid-automation |

## Store presence

| | App Store | Google Play |
| :--- | :--- | :--- |
| Screenshots | 6.9" iPhone required; 13" iPad required if the app runs on iPad; **1–10 per size per localization**; `.jpeg`/`.jpg`/`.png`; **no alpha** `[verified]`. There is **no 6.7" size in Apple's current list** `[verified]` | Phone required (min 2, max 8 `[snippet]`); tablet sets for large-screen eligibility `[snippet]` |
| Same size across locales | required `[verified]` | not required |
| Video | an **app preview file you upload** — 15–30 s, exact per-device-class upload resolution (**not** the screenshot resolution), H.264 or ProRes 422 HQ, ≤ 500 MB, ≤ 30 fps, footage captured from the app, up to 3 per localization `[verified]` | a **YouTube URL you paste**. There is **no uploadable video asset** `[verified]` |
| Video gotcha | the poster frame defaults to 5 s in and cannot be changed after approval without resubmitting `[verified]` | the URL must be a full `youtube.com/watch?v=…` link, public, embeddable, not age-restricted, monetization off `[snippet]` |
| Privacy declaration | App Privacy answers, `PrivacyInfo.xcprivacy`, required-reason API codes, third-party SDK signatures `[verified]` | **Data safety** form, and it must match what your SDKs actually do `[verified]` |
| Rating | Apple's age-rating questionnaire | **IARC** questionnaire, re-answered if content changes `[verified]` |

Regenerating a screenshot set is a day. Getting a privacy declaration wrong is a code change plus a
review cycle — which is the argument for phase 6 running early.

## Rollout and recovery

| | App Store | Google Play |
| :--- | :--- | :--- |
| Gradual release | **phased release** for automatic updates to existing users; the version itself goes live in full `[verified]` | **staged rollout**: `status: "inProgress"` plus a `userFraction` strictly between 0 and 1 — a double, so `0.1` means 10%, not `10` `[verified]` |
| Pause | pause phased release `[unverified]` | `status: "halted"`, then resume by setting `inProgress` with a fraction, or finish with `completed` `[verified]` |
| Roll back | **no rollback.** Remove from sale, or ship a higher version | **no rollback.** Halt, then ship a higher `versionCode` |
| Forced-update prompt | none built in | `inAppUpdatePriority`, integer 0–5, **cannot be changed once the release is rolled out** `[verified]` — set it on the first write or not at all |
| Geographic limiting | availability by territory | `countryTargeting`, **only settable on `inProgress` releases in the production track** `[verified]` |
| Retaining old builds | n/a | `versionCodes` on a `TrackRelease` **must include the codes to retain**; omitting older codes de-lists them `[verified]` |
| Review timeline | hours to days routine, longer for a first version `[unverified]` | hours to days routine, days to over a week for a first release; **Google publishes no SLA** `[unverified]` |
| Publishing hold | none | **Managed publishing**: if on, an approved release does **not** go live until you press Publish `[verified-in-practice]` — check it before diagnosing a stuck release |

Neither store lets you un-ship. Both let you stop shipping. That distinction is the whole reason to
start a rollout at a small fraction — details and the hotfix path in `rollout-and-after.md`.

## Payments

The most volatile content in this plugin, and deliberately thin.

| | App Store | Google Play |
| :--- | :--- | :--- |
| Digital goods | StoreKit in-app purchase, with narrow, entitlement-gated exceptions that vary by jurisdiction `[unverified]` | Play Billing, with its own narrow alternatives `[unverified]` |
| Consequence of getting it wrong | one of the highest-risk rejection surfaces on both stores | same |
| How to resolve it | read the current guideline text at the moment you need it — the App Store Review Guidelines pages fetch as **plain HTML** and are reachable with `apple-docs` | `android docs search` via `android-cli`, plus Play policy pages |

**Do not answer an IAP-policy question from memory, and do not answer it from this table.** Fetch the
current wording. The rules have changed more than once a year, they differ by region, and a stale
answer here becomes a paywall rebuild.

## Cost-of-change summary

| Decision | Change after launch |
| :--- | :--- |
| Bundle id / `applicationId` | **Impossible.** New app, no upgrade path |
| Account type | Very high. Re-registration and a transfer or republish |
| Paid → free on Play | Possible. Free → paid is not `[snippet]` |
| Signing key | Recoverable for an Android upload key; unrecoverable for an unenrolled app signing key |
| Minimum OS | Raising drops users; lowering multiplies test surface |
| Permissions and collected data | Declaration forms, possibly a narrower-API rewrite, and a review cycle |
| Third-party SDK | Privacy manifests, signatures, Data safety answers |
| IAP model | Paywall, server, entitlements, and the riskiest review surface |
| Version scheme | Cannot reclaim a spent number; only forward |
| Screenshots, description, icon | Cheap. These are the things that *are* meant to change |
