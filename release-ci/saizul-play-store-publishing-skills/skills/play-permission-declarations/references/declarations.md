# Declaration and disclosure templates

Write in plain English. Reviewers compare the declaration with the app, the listing and the
video; any mismatch is a rejection.

## Declaration text pattern

```text
Core feature: <name of the feature as it appears in the app>
Why this permission: <what the feature does with it, step by step>
Why alternatives do not work: <photo picker / SMS Retriever / foreground location ... and why not>
Where users find it: <screen path, e.g. Home > Trips > Start trip>
User control: <how users can turn it off>
```

Example (background location, delivery rider app):
```text
Core feature: live trip tracking for riders during an active delivery.
Why: the customer sees the rider's location while the rider uses navigation in another app,
so location is needed while our app is in the background, only between "Start trip" and "End trip".
Alternatives: foreground-only location stops when the rider switches to navigation.
Where: Home > Orders > Start trip. User control: End trip stops tracking; Settings > Location.
```

## Prominent disclosure template

Shown in the app before the system permission prompt, not only in the privacy policy:

```text
<App> collects location data to <feature> even when the app is closed or not in use.
This data is <used for X / shared with Y / not shared>.
[Not now]   [Continue]
```

Bangla version:
```text
<App> আপনার লোকেশন ডেটা সংগ্রহ করে <ফিচার> এর জন্য, অ্যাপ বন্ধ থাকলেও।
এই ডেটা <কীভাবে ব্যবহার / কার সাথে শেয়ার হয়>।
[এখন না]   [চালিয়ে যান]
```

## Video checklist

- 30-90 seconds, screen recording of a release build on a real device.
- Show: opening the feature, the prominent disclosure, the system prompt, the feature working
  (for background use: switch to another app and show it still working).
- No music needed; captions help. Upload unlisted to YouTube and paste the link.

## Foreground service types

For each `foregroundServiceType` (dataSync, location, mediaPlayback, camera, microphone,
connectedDevice, health, remoteMessaging, shortService, specialUse, ...): describe the
user-visible task, what starts and stops it, and what happens if it is interrupted. Prefer
WorkManager for deferrable work.

## Common library culprits

- Old image pickers: READ_EXTERNAL_STORAGE, READ_MEDIA_IMAGES (use photo picker versions)
- Some SMS/OTP plugins: READ_SMS, RECEIVE_SMS (use SMS Retriever / User Consent API)
- Some analytics or ad SDKs: READ_PHONE_STATE, QUERY_ALL_PACKAGES
- Updater libraries: REQUEST_INSTALL_PACKAGES (use Play in-app updates)
