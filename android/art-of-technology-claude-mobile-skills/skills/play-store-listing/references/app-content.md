# App content declarations

Research date: 2026-08-05. Play Console Help was CONNECT-blocked, so the mechanics below are
`[snippet]` or `[unverified]` unless marked otherwise. The Console's own **App content**
page is the ground truth and shows exactly which forms are outstanding — check it rather than
reasoning from this page alone.

Everything here lives under Play Console → **App content** (sometimes surfaced as **Policy → App
content**). Each incomplete form blocks production publishing and shows up in the
"Your app cannot be published until you complete the following" list.

## The blocking set

| Declaration | Blocks production | Confidence |
|---|---|---|
| Privacy policy URL | yes | `[unverified]`; verified only for the default-handler case |
| Data safety form | yes | `[snippet]` |
| Content rating (IARC) questionnaire | yes | `[snippet]` |
| Ads declaration | yes | `[unverified]` |
| Target audience and content | yes | `[unverified]` |
| News app declaration | conditional | `[unverified]` |
| Government apps / financial features / health apps | conditional | `[unverified]` |
| Data deletion | conditional | `[unverified]` |

## 1. Privacy policy URL

- Must be a **publicly accessible, stable URL** — no login wall, no PDF behind a redirect chain,
  no Google Doc that could be unshared.
- Must cover **this app specifically** by name. A generic company policy that never mentions the
  app is a frequent rejection.
- Must disclose what the app collects, why, who it is shared with, retention, and how a user
  requests deletion — and must be consistent with the Data safety answers.
- Required for all apps `[unverified]`. Explicitly required for apps requesting default
  SMS/Phone/Assistant handler status
  `[verified: developer.android.com/guide/topics/permissions/default-handlers]`.
- Also link it from inside the app. Reviewers look for it, and it is required in some categories.

Check it is live before submitting:

```bash
curl -sSI https://example.com/privacy | head -n 1     # expect 200, not 301 to a login page
```

## 2. Data safety form

The Data safety form drives the "Data safety" card on the listing. Its answers are checked
against runtime behaviour, network traffic, and the SDKs in the bundle. A mismatch is one of the
top rejection causes.

What it asks:

- Which data types are **collected** (leave the device) and which are **shared** (go to a third
  party).
- The purpose of each (app functionality, analytics, advertising, personalisation, fraud
  prevention, …).
- Whether collection is required or optional.
- Whether data is **encrypted in transit**.
- Whether users can **request deletion**.

Rules that catch people out:

- It must cover **third-party SDK behaviour**, not just your own code. An analytics or ads SDK
  collecting an identifier is your declaration to make.
- Since the **2025-04-10** policy update, `Settings.Secure.ANDROID_ID` counts explicitly as
  *"Device or other IDs"* and must be declared if any SDK reads it. `[snippet]`
- The advertising ID is *"Device or other IDs"*. If you use it, also declare
  `com.google.android.gms.permission.AD_ID` in the manifest for API 33+.
- Anything the app sends to a crash reporter (device model, OS, app version, stack traces) is
  collection.

### Auditing SDKs against your answers

```bash
# every dependency that ships into the release bundle
./gradlew :app:dependencies --configuration releaseRuntimeClasspath > deps.txt

# the usual suspects that force a Data safety entry
grep -Ei 'firebase|crashlytics|analytics|admob|play-services-ads|facebook|appsflyer|adjust|\
amplitude|mixpanel|segment|sentry|braze|onesignal|branch|singular|kochava' deps.txt

# permissions the merged manifest actually ends up with (SDKs inject their own)
./gradlew :app:processReleaseManifest
grep 'uses-permission' app/build/intermediates/merged_manifests/release/AndroidManifest.xml
```

The merged manifest is the one that matters. An SDK can add `AD_ID` or `ACCESS_NETWORK_STATE`
without it ever appearing in your source manifest.

Cross-check each SDK's own published data-safety guidance — the major vendors publish a
"Data safety section" mapping. Copy their declared types rather than guessing.

## 3. Content rating (IARC) questionnaire

- Every app on Play must have an IARC rating. Completed per-app in the Console; produces regional
  ratings (ESRB, PEGI, USK, ClassInd, and others) from one questionnaire.
- Must be **re-answered when app content changes** — adding user-generated content, chat, or
  gambling mechanics invalidates the previous answers.
- **Ads shown in the app must not be materially more mature than the app's own content.** An
  all-ages app serving an unfiltered ad network fails this. `[snippet]`
- Answer honestly and conservatively. An under-rating discovered later is a policy violation, not
  a correction.
- User-generated content triggers additional obligations: a reporting mechanism, moderation, and
  a way to block users.

## 4. Ads declaration

- Declare whether the app **contains ads**. This drives the "Contains ads" badge on the listing.
- Declaring "no ads" while shipping an ad SDK is a straightforward rejection.
- Interstitial ad behaviour is separately policed: no full-screen ads that cannot be dismissed,
  no ads triggered by the back button, no ads that interrupt gameplay in a way that causes
  accidental clicks.
- If the app targets children, the ad SDK must be **Families self-certified** and must not serve
  interest-based ads. `[unverified]`

## 5. Target audience and content

- Declare the target age bands.
- Selecting **any under-13 band** enrols the app in the **Designed for Families** programme:
  Families-self-certified ad SDKs only, no interest-based advertising to children, stricter
  content standards, and an additional content review. `[unverified]`
- A "mixed audience" app (adults and children) still triggers the children's rules for the
  child-directed portion.
- Do not select a child band casually to widen reach. It materially changes what the app is
  allowed to do and adds review time.

## 6. Conditional declarations

Triggered by category, feature, or content:

| Form | Trigger |
|---|---|
| News app | The app is categorised as News & Magazines or publishes news |
| Financial features | Lending, crypto, payments, investment, insurance features |
| Health apps | Health, medical, or clinical functionality |
| Government apps | The app is published on behalf of a government entity |
| Data deletion | The app supports account creation — a deletion path must be offered |

All `[unverified]`. The Console surfaces whichever apply.

## Consistency audit

The three artefacts that must agree — reviewers diff them:

1. The **privacy policy** text.
2. The **Data safety** answers.
3. The app's **actual behaviour**: merged-manifest permissions, runtime permission prompts,
   network traffic, and bundled SDKs.

Run this before every submission where dependencies changed:

- [ ] List every permission in the merged release manifest
- [ ] List every third-party SDK in `releaseRuntimeClasspath`
- [ ] For each, find the matching data type in the Data safety form
- [ ] For each, find the matching sentence in the privacy policy
- [ ] Confirm nothing is declared that the app does not actually do — over-declaring is not safe
      either; it triggers questions
- [ ] Confirm the deletion path in the policy actually works

Any row without a match in all three places is a finding.
