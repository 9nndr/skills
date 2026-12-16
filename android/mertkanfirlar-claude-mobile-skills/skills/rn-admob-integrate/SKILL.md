---
name: rn-admob-integrate
description: Integrate Google AdMob into a React Native app the safe way — test ads in dev, real ads in prod, banner/interstitial/rewarded units, and the consent/policy steps that prevent an account ban. Use when the user wants to monetize an RN app with ads.
---

# AdMob Integration for React Native

Monetizing with AdMob is easy to get working and easy to get **banned** for. This skill does both: wires ads in, and keeps the account safe.

## The one rule that saves your account

**Never load real ad units in development or on your own device during testing.** Clicking your own real ads = invalid traffic = account termination. Gate it:

```ts
import { TestIds } from 'react-native-google-mobile-ads';

const bannerId = __DEV__ ? TestIds.BANNER : 'ca-app-pub-XXX/realBanner';
```

Keep `USE_TEST_ADS = __DEV__` as a single source of truth so test/real can never cross.

## Setup

```bash
npm install react-native-google-mobile-ads
```

`app.json` / native config needs the **App ID** (not the unit ID):
```json
{ "react-native-google-mobile-ads": { "android_app_id": "ca-app-pub-XXX~XXX" } }
```

Initialize once at startup:
```ts
import mobileAds from 'react-native-google-mobile-ads';
await mobileAds().initialize();
```

## Ad formats — when to use which

| Format | Use for | Watch out |
|---|---|---|
| Banner | passive, always-visible | don't stack near interactive UI (accidental clicks = policy strike) |
| Interstitial | natural breaks (level end, screen transition) | never on app launch or mid-action |
| Rewarded | opt-in value exchange ("watch for a hint") | must actually grant the reward |
| App Open | cold start / resume | hard frequency caps or you'll be flagged |

## Consent (required in EU/UK — and Play will reject you without it)

Use the UMP SDK to request consent **before** the first ad:
```ts
import { AdsConsent } from 'react-native-google-mobile-ads';
const info = await AdsConsent.requestInfoUpdate();
if (info.isConsentFormAvailable) await AdsConsent.showForm();
```

## Pre-ship checklist

- [ ] All unit IDs gated behind `__DEV__` test IDs
- [ ] App ID (not unit ID) in native config
- [ ] UMP consent flow runs before first ad
- [ ] No ads overlapping buttons / navigation
- [ ] Interstitials only at natural breaks, frequency-capped
- [ ] Tested that you personally never see a *real* ad before launch
