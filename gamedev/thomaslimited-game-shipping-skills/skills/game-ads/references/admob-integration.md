# AdMob integration

Verified 2026-09-24 against [AdMob Android docs](https://developers.google.com/admob/android/quick-start).

## Correct initialization order

Getting this order wrong is the most common integration defect, and it is invisible in testing
because consent is not required in most test geographies.

```kotlin
// 1. Consent BEFORE ads.
val consentInformation = UserMessagingPlatform.getConsentInformation(context)
consentInformation.requestConsentInfoUpdate(
    activity,
    ConsentRequestParameters.Builder().build(),
    {   // success
        UserMessagingPlatform.loadAndShowConsentFormIfRequired(activity) { formError ->
            if (consentInformation.canRequestAds()) initializeAds()
        }
    },
    { requestError -> /* log; canRequestAds() may still be true from a stored choice */ }
)

// 2. Ads SDK, once, guarded so it never runs twice.
private fun initializeAds() {
    if (isInitialized.getAndSet(true)) return
    MobileAds.initialize(context) { /* adapter status */ }
}

// 3. Also check on later launches — a stored consent means no form is shown.
if (consentInformation.canRequestAds()) initializeAds()
```

Dependency: `implementation("com.google.android.ump:user-messaging-platform:4.0.0")` plus the ads
SDK. The AdMob **application ID** goes in `AndroidManifest.xml` as
`com.google.android.gms.ads.APPLICATION_ID` meta-data; a missing or wrong one crashes at launch
with a clear message, which is the good case.

## Privacy options entry point

```kotlin
if (consentInformation.privacyOptionsRequirementStatus ==
        ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED) {
    // show a persistent "Privacy options" row in Settings
}
// on tap:
UserMessagingPlatform.showPrivacyOptionsForm(activity) { /* error */ }
```

This is required in the EEA/UK under the DMA-era rules. A settings row that appears only when
required is the correct behaviour; a row that is always there is also fine and simpler.

## Test ad units — use these, always, in development

| Format | Android test unit |
|---|---|
| Banner | `ca-app-pub-3940256099942544/6300978111` |
| Interstitial | `ca-app-pub-3940256099942544/1033173712` |
| Rewarded | `ca-app-pub-3940256099942544/5224354917` |
| Rewarded interstitial | `ca-app-pub-3940256099942544/5354046379` |
| Native | `ca-app-pub-3940256099942544/2247696110` |
| App open | `ca-app-pub-3940256099942544/9257395921` |

iOS equivalents are published on the same page under the iOS tab. Additionally register your
physical device:

```kotlin
MobileAds.setRequestConfiguration(
    RequestConfiguration.Builder()
        .setTestDeviceIds(listOf("YOUR_DEVICE_HASH_FROM_LOGCAT"))
        .build()
)
```

Wire the unit IDs so that debug builds cannot use production IDs — a build-config field or a
`DevFlags` constant, not a comment reminding you to swap them back.

## Rewarded ads — the only correct reward flow

```kotlin
rewardedAd.show(activity) { rewardItem ->
    // This callback is the ONLY place the reward may be granted.
    grantReward(rewardItem.amount, rewardItem.type)
}
```

Rules that keep players honest and you solvent:

- Grant **only** in the earned-reward callback. Not in `onAdDismissedFullScreenContent`, which
  also fires when the user closes early.
- Preload the next ad after dismissal, not at the moment of the tap — a tap that waits on a
  network round trip reads as a broken button.
- If no ad is loaded, either hide the offer or show it disabled with a reason. Never show a
  reward offer that fails silently.
- Server-side verification (SSV) if the reward has real value (soft currency that converts to
  progression). Set the SSV callback URL on the ad unit and verify the signature.

## Full-screen ad lifecycle

Every full-screen format needs the same four things:

1. a single in-flight load (no duplicate requests)
2. a null-out of the reference in `onAdDismissedFullScreenContent` before preloading the next
3. pausing your game loop and audio in `onAdShowedFullScreenContent`, resuming on dismissal
4. an app-level guard so two full-screen ads can never stack

On Android, ads show in your activity; a game engine that renders continuously will keep burning
battery and playing music behind the ad if you skip step 3.

## Frequency capping

Implement it yourself; do not rely on network-side caps alone.

```
show interstitial only if ALL of:
  - session has lasted > 60s
  - >= 3 minutes since the last full-screen ad
  - >= 3 level completions since the last interstitial
  - the player is not in their first session
  - the player has no remove-ads entitlement
```

First-session suppression is the highest-value rule in that list: an ad before a player has
decided they like the game is the cheapest way to lose them.

## Remove-ads entitlement

Ads must stop **instantly** when the purchase completes — no restart, no relaunch. In practice:

```
adsEnabled = not entitlements.is_covered("remove_ads")
```

checked at every show site, and an event that hides existing banners the moment the entitlement
changes. Also: a player who bought remove-ads must still be able to watch **rewarded** ads if
rewarded ads grant something they want; make that a deliberate decision and state it on the
store page, because both answers annoy someone.

## Mediation ≠ more code at the call site

If you later add mediation, the show/load call sites should not change. Wrap the ad SDK behind
your own `AdService` with `loadRewarded()`, `showRewarded(onEarned)`, `isReady()` from day one.
Swapping AdMob for MAX then touches one file.
