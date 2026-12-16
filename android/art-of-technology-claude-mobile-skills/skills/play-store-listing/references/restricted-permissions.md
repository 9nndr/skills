# Restricted permissions and declaration forms

A **Permissions Declaration Form** appears in Play Console when the manifest contains a
restricted permission. Filling it in means a human review, a justification, often a demo video,
and weeks of latency. **Almost always the right move is to use the narrower API and avoid the
form entirely.**

Unlike most of this skill, the permission policies below were largely readable during research
(2026-08-05) — `developer.android.com` was reachable. Rows are marked accordingly.

## Start here: what does the app actually declare?

```bash
# source manifest
grep 'uses-permission' app/src/main/AndroidManifest.xml

# merged manifest — the one Play sees; SDKs inject permissions you never wrote
./gradlew :app:processReleaseManifest
grep 'uses-permission' app/build/intermediates/merged_manifests/release/AndroidManifest.xml

# or straight from the built bundle
bundletool dump manifest --bundle=app-release.aab --xpath=/manifest/uses-permission/@android:name
```

Diff the two. Every permission that appears only in the merged manifest came from a dependency —
find which one and decide whether you want that dependency.

Remove an SDK-injected permission you do not want:

```xml
<uses-permission
    android:name="com.google.android.gms.permission.AD_ID"
    tools:node="remove" />
```

## The table

| Permission | Policy | Narrower alternative | Confidence |
|---|---|---|---|
| `QUERY_ALL_PACKAGES` | Allowed only in **rare** cases where the app must query all installed apps independent of their components. Permitted categories named on the page: **accessibility apps, browsers, device management apps, security apps, antivirus apps** | Declare `<queries>` elements for the specific intents/packages you care about, or rely on automatically-visible apps. This needs no form and no review | `[verified: developer.android.com/training/package-visibility/declaring]` |
| `ACCESS_BACKGROUND_LOCATION` | Play's location policy restricts background location to apps where it is a **core feature**. Examples given: family location sharing, IoT geofencing. Declaration plus review required | Use foreground location with a foreground service while the user is actively using the feature. Or use geofencing APIs that do not need continuous background access. Or ask for background access only at the moment the feature is enabled | `[verified: developer.android.com/training/location/permissions]` |
| `MANAGE_EXTERNAL_STORAGE` (All files access) | Restricted for apps targeting **API 30+** since **May 2021**. Permitted categories: **file managers, backup & restore, anti-virus, document management, on-device file search, disk/file encryption, device-to-device data migration**. Use must be **directly tied to core functionality**, and privacy-friendlier APIs must be demonstrably insufficient | Storage Access Framework (`ACTION_OPEN_DOCUMENT`, `ACTION_OPEN_DOCUMENT_TREE`) for user-chosen files and folders; MediaStore for media; app-specific storage for your own data | `[verified: developer.android.com/training/data-storage/manage-all-files]` |
| SMS / Call Log group — `READ_SMS`, `SEND_SMS`, `RECEIVE_SMS`, `READ_CALL_LOG`, `WRITE_CALL_LOG`, `PROCESS_OUTGOING_CALLS` | Only for apps registered as the user's **default SMS handler**, or default **Phone** or **Assistant** handler. Requirements: the app actually performs the core function; has a privacy policy; core functionality is clear in the Play listing; declares only appropriate permissions; **must request default-handler status BEFORE requesting the permissions** | For OTP autofill use the **SMS Retriever API** or **SMS User Consent API** — neither needs an SMS permission. For sending, hand off to the user's SMS app with an `ACTION_SENDTO` intent | `[verified: developer.android.com/guide/topics/permissions/default-handlers]` |
| `READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO` (Photo & Video Permissions policy) | Introduced **Oct 2023**. Broad access allowed only where the app's core use requires it. One-time or limited use must migrate to the Android photo picker. Declaration form required from **2024-09-18**; non-compliant apps blocked from updating from **2025-01-22**; extension to **2025-05-28**, after which removal | The **Android photo picker** (`ACTION_PICK_IMAGES` / `PickVisualMedia`). No permission at all, works back to Android 4.4 via `photopicker` in Play services | `[snippet]` on the policy dates; the photo picker itself is standard |
| `USE_EXACT_ALARM` (API 33+, auto-granted, non-revocable) | *"subject to an upcoming Google Play policy with limited eligible use cases."* Eligible: alarm-clock and calendar-reminder style apps | Use `SCHEDULE_EXACT_ALARM` (user-granted) and gate on `alarmManager.canScheduleExactAlarms()`. Or use `WorkManager` / inexact alarms if the timing does not need to be exact | policy pointer `[verified: developer.android.com/develop/background-work/services/alarms/schedule]`; the eligible-use list `[unverified]` |
| `SCHEDULE_EXACT_ALARM` (API 31+, user-granted, revocable) | Broader use cases, no declaration form. **Not pre-granted** on fresh installs of apps targeting API 33+ on Android 14+; denied after a backup-restore transfer; pre-existing installs keep the grant | Gate every use with `alarmManager.canScheduleExactAlarms()` and fall back to inexact scheduling. Never assume the grant | `[verified: same page]` |
| `AD_ID` (`com.google.android.gms.permission.AD_ID`) | Must be declared in the manifest for apps targeting API 33+ that use the advertising ID, and declared in the Data safety form | Use an app-set ID (`AppSetIdClient`) for analytics that only needs to correlate within your own apps — it is not an advertising identifier and needs no permission | `[unverified]` |
| `REQUEST_INSTALL_PACKAGES` | Own eligibility review. Essentially only for app stores, device management, and file managers | Do not self-update. Ship through Play | `[unverified]` |
| Accessibility Service API | Own declaration. Must genuinely serve users with disabilities; using it for automation or overlays is a removal-grade violation | For your own app's automation use in-app APIs; for cross-app, there is no compliant alternative — reconsider the feature | `[unverified]` |
| `VpnService` | Own declaration; must be the app's core purpose and must disclose traffic handling | None | `[unverified]` |
| `USE_FULL_SCREEN_INTENT` | Own declaration; restricted to calling and alarm apps on recent Android versions | Use a high-priority notification with a heads-up presentation | `[unverified]` |

## Working the audit

For each permission in the merged manifest, answer three questions in order:

1. **Is it used at all?** Search for the API calls it gates. Unused permissions are pure
   downside — delete them.
2. **Is there a narrower API?** Column three above. Switching costs a day of work; a declaration
   form costs weeks of review and can be denied.
3. **If the declaration is unavoidable**, does the app fall into one of the *named permitted
   categories*? If not, the declaration will be denied and you have burned the review cycle.

## What a declaration form needs

Prepare these before starting the form `[unverified]`:

- A short written justification tying the permission to a **core, user-visible feature**.
- A **demo video** — usually an unlisted YouTube link — showing the exact in-app flow that needs
  the permission, from launch to the moment it is used. Reviewers watch it. A video that does not
  reach the feature is a denial.
- Confirmation that the store listing describes the feature. A permission that no one reading
  the listing would expect is a denial.
- Whichever permitted category you are claiming, named explicitly.

## Cheap wins

```xml
<!-- limit an SDK-injected permission to old API levels only -->
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"
    android:maxSdkVersion="28" />

<!-- drop a permission a dependency added -->
<uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"
    tools:node="remove" />
```

Both need `xmlns:tools="http://schemas.android.com/tools"` on the `<manifest>` element.

`WRITE_EXTERNAL_STORAGE` capped at `maxSdkVersion="28"` is the single most common easy fix — many
older libraries still request it unconditionally, and on modern targets it does nothing except
attract scrutiny.
