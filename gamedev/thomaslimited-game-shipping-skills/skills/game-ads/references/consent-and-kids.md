# Consent, privacy and children

Verified 2026-09-24. This is the part of ad integration that carries legal and account-termination
risk rather than bug risk. When in doubt, serve non-personalized ads — the revenue difference is
smaller than one policy strike.

## The three separate mechanisms people confuse

| Mechanism | Platform | What it governs |
|---|---|---|
| **UMP consent (TCF)** | both | legal basis to use personal data for ads in the EEA/UK |
| **ATT** | iOS only | access to the IDFA for cross-app tracking |
| **Child-directed tags** | both | whether this *app or user* may receive personalized ads at all |

They stack. A children's app in Germany on iOS needs all three handled, and the child-directed
tag overrides whatever consent says.

## UMP, in order

Every launch, before any ad request:

1. `UserMessagingPlatform.getConsentInformation(context)`
2. `requestConsentInfoUpdate(activity, params, onSuccess, onFailure)` — tells you whether a form
   is required in this user's region and whether a privacy entry point is needed
3. `loadAndShowConsentFormIfRequired(activity) { error -> … }`
4. `canRequestAds()` — **gate ads SDK initialization on this**, not on the form callback alone
5. `getPrivacyOptionsRequirementStatus()` → if `REQUIRED`, show a persistent settings control that
   calls `showPrivacyOptionsForm()`

Testing consent flows outside the EEA:

```kotlin
val debugSettings = ConsentDebugSettings.Builder(context)
    .setDebugGeography(ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA)
    .addTestDeviceHashedId("YOUR_HASH")
    .build()
// consentInformation.reset() clears a stored choice — TESTING ONLY
```

You must configure the messages themselves in the AdMob console (Privacy & messaging ▸ GDPR, and
the IAB TCF settings). An app with the SDK integrated but no published message shows nothing and
silently serves nothing in the EEA.

## Apple ATT

- Requires `NSUserTrackingUsageDescription` in `Info.plist` with a specific, honest sentence.
- Call `ATTrackingManager.requestTrackingAuthorization` **after** a short explanation screen of
  your own. Apple rejects apps that precondition functionality on consent, and users decline a
  cold prompt at a much higher rate.
- Denied ATT ≠ no ads. It means contextual ads only.
- For a children's app, do not ask at all — you should not be tracking.

## Child-directed configuration

```kotlin
MobileAds.setRequestConfiguration(
    RequestConfiguration.Builder()
        .setTagForChildDirectedTreatment(
            RequestConfiguration.TAG_FOR_CHILD_DIRECTED_TREATMENT_TRUE)
        .setMaxAdContentRating(RequestConfiguration.MAX_AD_CONTENT_RATING_G)
        .build()
)
```

| Setting | Values | Effect when TRUE |
|---|---|---|
| `setTagForChildDirectedTreatment` | `TRUE` / `FALSE` / `UNSPECIFIED` | COPPA treatment: disables interest-based ads and remarketing, stops transmission of the advertising identifier |
| `setTagForUnderAgeOfConsent` | `TRUE` / `FALSE` / `UNSPECIFIED` | GDPR-minor treatment: disables personalized advertising including remarketing, blocks third-party ad vendor requests |
| `setMaxAdContentRating` | `G` / `PG` / `T` / `MA` | caps returned ad content rating |

**Do not set both tags to TRUE.** If you do, child-directed takes precedence; Google applies the
most conservative treatment. Pick based on the app: a game *for children* sets child-directed;
a mixed-audience app sets under-age-of-consent for users who declared a young age behind a neutral
age screen.

`setMaxAdContentRating("G")` is not optional for a kids' game. Without it you will eventually
serve a gambling or dating ad into a seven-year-old's session, and the screenshot will reach
Twitter before it reaches you.

## Google Play Families ads policy

Applies when your Play Console **target audience** includes children.

- Only **self-certified ad SDKs** may serve children. Google publishes the list (AdMob/Ad Manager,
  Unity Ads, ironSource, Vungle and roughly ten more) with minimum certified versions. Check your
  exact SDK version against the list, not just the vendor name.
- A mixed-audience app may use non-certified SDKs **only** for users established as adults, via a
  **neutral age screen** — one that does not encourage a particular answer and is not repeatable
  until the user gets the answer they want.
- Ads shown to children must be age-appropriate, must not be disruptive or deceptive, and must not
  be designed to be mistaken for gameplay (no fake close buttons, no ads that look like game UI).
- Your Play Console declarations — target audience, ads presence, data safety — must match the
  shipped behaviour. A mismatch is itself the violation, even if the ads are fine.
- Verify SDK compliance yourself: Google is explicit that the developer, not the vendor, carries
  responsibility for whatever the SDK does.

## Apple, children and 2026 age rules

- **Kids Category**: no behavioural advertising, no third-party analytics without consent, and
  any ads must be human-reviewed and age-appropriate. Practically: contextual ads only, or none.
- **Age ratings** were extended to 4+ / 9+ / 13+ / 16+ / 18+ with new content questions; existing
  apps had to answer them.
- **Declared Age Range API** (iOS/iPadOS/macOS) lets a parent share a child's age *range* with
  apps, with no birth date. Rollout is jurisdiction-driven: age categories are shared with apps
  that request them for new accounts in Utah from 6 May 2026 and Louisiana from 1 July 2026, and
  Apple began blocking 18+ downloads for unverified users in Brazil, Australia and Singapore on
  24 Feb 2026. If your app has any age-conditional behaviour, read the age range instead of asking
  the child.

## Data safety / privacy labels

Whatever the ad SDK collects, **you** declare. Advertising ID, approximate location, device
identifiers, app interactions. The store forms ask about collection *and* sharing *and* purpose.
An ad SDK is sharing with a third party for advertising purposes — say so. Under-declaring here is
a common cause of update rejection, and the fix costs a review cycle.

Practical approach: read the SDK vendor's published data-safety guidance, copy it into your
declaration, then remove what you have actually disabled with the child-directed tags — and keep a
note of why, because the next person to update the forms will not remember.
