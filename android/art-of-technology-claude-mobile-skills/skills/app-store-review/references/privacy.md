# Privacy: questionnaire, manifest, required-reason APIs, ATT, purpose strings

Read on **2026-08-05**. Confidence marks: `[verified]` = read off a primary Apple page on that date.
`[snippet]` = secondary source only. `[unverified]` = not confirmed anywhere.

---

## 1. The App Privacy questionnaire

`[verified: https://developer.apple.com/app-store/app-privacy-details/]`

Three buckets: **Data Used to Track You**, **Data Linked to You**, **Data Not Linked to You**.

Data type categories, verbatim: Contact Info (Name, Email Address, Phone Number, Physical Address,
Other User Contact Info); Health & Fitness (Health, Fitness); Financial Info (Payment Info, Credit
Info, Other Financial Info); Location (**Precise Location** = ≥3 decimal places, **Coarse
Location**); Sensitive Info; Contacts; User Content (Emails/Text Messages, Photos/Videos, Audio
Data, Gameplay Content, Customer Support, Other); Browsing History; Search History; Identifiers
(User ID, Device ID); Purchases (Purchase History); Usage Data (Product Interaction, Advertising
Data, Other); Diagnostics (Crash Data, Performance Data, Other); Surroundings (Environment
Scanning); Body (Hands, Head); Other Data Types.

**"Tracking"** means linking data collected from your app about a user or device with **Third-Party
Data** for targeted advertising or advertising measurement, **or** sharing data with a data broker.
It is **not** tracking to: link solely on-device with no off-device identification; share with data
brokers solely for fraud prevention or security; share with consumer reporting agencies for credit
reporting `[verified]`.

**Optional-disclosure exception.** A data type may be omitted only if **all** of these hold: it is
not used for tracking; not used for third-party advertising, your own advertising or marketing, or
other purposes; collection is infrequent, not part of primary functionality, and optional for the
user; and the user affirmatively provides it each time through the app's UI with their name or
account displayed. There are separate carve-outs for regulated financial services and IRB-approved
health research `[verified]`.

Two operational facts `[verified]`: **data collected by third-party partners counts as yours**, and
responses can be updated at any time **without a new app submission**. There is therefore never a
reason to leave an inaccurate label in place until the next release.

---

## 2. `PrivacyInfo.xcprivacy`

Top-level keys `[verified: https://developer.apple.com/documentation/bundleresources/app-privacy-configuration]`:

| Key | Type | Contents |
|---|---|---|
| `NSPrivacyTracking` | Boolean | true only if the app or an SDK tracks as defined above |
| `NSPrivacyTrackingDomains` | Array of Strings | domains used for tracking |
| `NSPrivacyCollectedDataTypes` | Array of Dictionaries | `NSPrivacyCollectedDataType`, `NSPrivacyCollectedDataTypeLinked` (Bool), `NSPrivacyCollectedDataTypeTracking` (Bool), `NSPrivacyCollectedDataTypePurposes` (Array) |
| `NSPrivacyAccessedAPITypes` | Array of Dictionaries | `NSPrivacyAccessedAPIType` (String), `NSPrivacyAccessedAPITypeReasons` (Array of String) |

**Placement, verbatim** `[verified: https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api]`:

> For each executable or dynamic library in an app that uses a required reason API, the bundle that
> includes the executable or dynamic library needs to include a privacy manifest file that reports
> the API.

So a third-party SDK **cannot** rely on the app's manifest, and the app **cannot** rely on an SDK's.
Typical path: `MyApp/PrivacyInfo.xcprivacy` at the app target root, added to Copy Bundle Resources
`[unverified]`.

Worked example:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>NSPrivacyTracking</key>
  <false/>
  <key>NSPrivacyTrackingDomains</key>
  <array/>

  <key>NSPrivacyCollectedDataTypes</key>
  <array>
    <dict>
      <key>NSPrivacyCollectedDataType</key>
      <string>NSPrivacyCollectedDataTypeCrashData</string>
      <key>NSPrivacyCollectedDataTypeLinked</key>
      <false/>
      <key>NSPrivacyCollectedDataTypeTracking</key>
      <false/>
      <key>NSPrivacyCollectedDataTypePurposes</key>
      <array>
        <string>NSPrivacyCollectedDataTypePurposeAppFunctionality</string>
      </array>
    </dict>
  </array>

  <key>NSPrivacyAccessedAPITypes</key>
  <array>
    <dict>
      <key>NSPrivacyAccessedAPIType</key>
      <string>NSPrivacyAccessedAPICategoryUserDefaults</string>
      <key>NSPrivacyAccessedAPITypeReasons</key>
      <array><string>CA92.1</string></array>
    </dict>
    <dict>
      <key>NSPrivacyAccessedAPIType</key>
      <string>NSPrivacyAccessedAPICategoryFileTimestamp</string>
      <key>NSPrivacyAccessedAPITypeReasons</key>
      <array><string>C617.1</string></array>
    </dict>
  </array>
</dict>
</plist>
```

The individual `NSPrivacyCollectedDataType*` and `…Purpose*` string values are `[unverified]` — the
key **names** are verified, the enum members are not. Resolve them from the JSON endpoint (see
`refresh-sources.md`) before writing a manifest that declares collection.

Cross-check the finished manifest with a **Privacy Report** from Xcode Organizer, which aggregates
the app's manifest with every embedded SDK's `[unverified]`.

---

## 3. Required-reason APIs — all five categories, all 17 codes

**Deadline, verbatim** `[verified]`:

> Starting May 1, 2024, apps that don't describe their use of required reason API in their privacy
> manifest file aren't accepted by App Store Connect.

Note the naming asymmetry: the key is `NSPrivacyAccessedAPIType`, but the **values** are
`NSPrivacyAccessedAPICategory…`.

Every row below was read from Apple's JSON documentation endpoints
(`.../nsprivacyaccessedapitypes/nsprivacyaccessedapitype.json` and
`.../nsprivacyaccessedapitypereasons.json`) and is `[verified]`. **These are all the categories and
all the codes.** If a use case fits none of them, the answer is Apple's request form — never an
invented code.

| Category | Code | Approved reason |
|---|---|---|
| `NSPrivacyAccessedAPICategoryFileTimestamp` | `DDA9.1` | Display file timestamps to the person using the device. Info may not be sent off-device |
| | `C617.1` | Access timestamps/size/metadata of files inside the app container, app group container, or the app's CloudKit container |
| | `3B52.1` | Access timestamps/size/metadata of files or directories the user specifically granted access to (e.g. document picker) |
| | `0A2A.1` | Third-party SDK wrapper function around file-timestamp APIs. **SDK-only.** Not allowed if the SDK exists primarily to wrap required-reason APIs |
| `NSPrivacyAccessedAPICategorySystemBootTime` | `35F9.1` | Measure elapsed time between in-app events / enable timers. Not sent off-device, except the elapsed-time value itself |
| | `8FFB.1` | Calculate absolute timestamps for in-app events. Absolute timestamps may leave the device; boot time may not |
| | `3D61.1` | Include boot time in an **optional** user-submitted bug report, prominently displayed to the person |
| `NSPrivacyAccessedAPICategoryDiskSpace` | `85F4.1` | Display disk space to the person using the device. Not sent off-device (narrow same-user local-network exception) |
| | `E174.1` | Check for sufficient disk space to write files, or delete files when low. **The app must behave observably differently** |
| | `7D9E.1` | Include disk space in an optional user-submitted bug report |
| | `B728.1` | Health research app detecting low disk space affecting research data collection. The app must offer no other functionality |
| `NSPrivacyAccessedAPICategoryActiveKeyboards` | `3EC4.1` | Custom keyboard app determining active keyboards. Providing a systemwide custom keyboard must be the app's primary functionality |
| | `54BD.1` | Present the correct customized UI. The app must have text fields and behave observably differently |
| `NSPrivacyAccessedAPICategoryUserDefaults` | `CA92.1` | Read/write information accessible only to the app itself |
| | `1C8F.1` | Read/write information accessible only to apps, extensions, or App Clips in the same App Group |
| | `C56D.1` | Third-party SDK wrapper function around user-defaults APIs. **SDK-only** |
| | `AC6B.1` | Read `com.apple.configuration.managed` / write `com.apple.feedback.managed` for MDM |

Which APIs land in each category `[verified: the same Apple pages, as examples]`: file timestamps —
`creationDate`, `modificationDate`, `stat()`; boot time — `systemUptime`, `mach_absolute_time()`;
disk space — `volumeAvailableCapacityKey`, `NSFileSystemFreeSize`; active keyboards —
`UITextInputMode.activeInputModes`; user defaults — `UserDefaults`.

Also `[verified]`: fingerprinting is **never** allowed, "regardless of whether a user gives your app
permission to track". Declared reasons must be accurate, consistent with the app's user-facing
functionality, and the data may only be used for the declared reason. New-reason requests go to
`https://developer.apple.com/contact/request/privacy-manifest-reason/`.

---

## 4. Third-party SDKs that need a manifest and a signature

`[verified: https://developer.apple.com/support/third-party-SDK-requirements/]`

You must include a privacy manifest **and a signature** for any listed SDK when: submitting a new
app that includes it; submitting an update that **adds** it; or using it as a **binary dependency**
(signatures required). **Any version** of a listed SDK, and any SDK that repackages one, is covered.
Apple's page states no explicit deadline date.

The published list, verbatim:

> Abseil, AFNetworking, Alamofire, AppAuth, BoringSSL / openssl_grpc, Capacitor, Charts,
> connectivity_plus, Cordova, device_info_plus, DKImagePickerController, DKPhotoGallery, FBAEMKit,
> FBLPromises, FBSDKCoreKit, FBSDKCoreKit_Basics, FBSDKLoginKit, FBSDKShareKit, file_picker,
> FirebaseABTesting, FirebaseAuth, FirebaseCore, FirebaseCoreDiagnostics, FirebaseCoreExtension,
> FirebaseCoreInternal, FirebaseCrashlytics, FirebaseDynamicLinks, FirebaseFirestore,
> FirebaseInstallations, FirebaseMessaging, FirebaseRemoteConfig, Flutter, flutter_inappwebview,
> flutter_local_notifications, fluttertoast, FMDB, geolocator_apple, GoogleDataTransport,
> GoogleSignIn, GoogleToolboxForMac, GoogleUtilities, grpcpp, GTMAppAuth, GTMSessionFetcher, hermes,
> image_picker_ios, IQKeyboardManager, IQKeyboardManagerSwift, Kingfisher, leveldb, Lottie,
> MBProgressHUD, nanopb, OneSignal, OneSignalCore, OneSignalExtension, OneSignalOutcomes, OpenSSL,
> OrderedSet, package_info, package_info_plus, path_provider, path_provider_ios, Promises, Protobuf,
> Reachability, RealmSwift, RxCocoa, RxRelay, RxSwift, SDWebImage, share_plus,
> shared_preferences_ios, SnapKit, sqflite, Starscream, SVProgressHUD, SwiftyGif, SwiftyJSON, Toast,
> UnityFramework, url_launcher, url_launcher_ios, video_player_avfoundation, wakelock,
> webview_flutter_wkwebview.

**Practical consequence:** any Flutter, React Native (through its transitive dependencies),
Firebase, or Facebook SDK app is almost certainly on this list. Bump those dependencies to a version
that ships `PrivacyInfo.xcprivacy` **and** a signature, or the upload draws an `ITMS-91053` /
`ITMS-91061` warning that becomes a rejection.

Audit the actual build, not the lockfile intent:

```bash
ls -d */*.framework */*.xcframework 2>/dev/null
find . -path '*.framework/PrivacyInfo.xcprivacy' -o -path '*.xcframework/*/PrivacyInfo.xcprivacy'
grep -E "$(printf '%s|' Firebase Alamofire Lottie SDWebImage OneSignal RxSwift Kingfisher SnapKit)" \
  Podfile.lock Package.resolved 2>/dev/null
```

---

## 5. ATT and `NSUserTrackingUsageDescription`

`[verified: https://developer.apple.com/documentation/bundleresources/information-property-list/nsusertrackingusagedescription]`

- If the app calls the App Tracking Transparency API, the usage-description string is **mandatory**.
  Verbatim: **"If you don't include a usage-description string, your app may crash when a user first
  launches it."**
- Request permission **before** tracking occurs — at first launch, or when a relevant feature is
  used (third-party SSO, for instance).
- Info.plist key `NSUserTrackingUsageDescription`; Xcode labels it "Privacy - Tracking Usage
  Description".
- Copy rules `[verified]`: sentence-style capitalization, appropriate ending punctuation, short and
  specific, and **do not include the app name** — the system already identifies it. Sentence
  fragments take no ending punctuation.

Guideline 5.1.2 requires explicit ATT permission before tracking `[verified]`.

---

## 6. Purpose strings

Guideline 5.1.1 requires purpose strings that "clearly and completely describe your use of the data"
`[verified]`. Every framework that gates on a permission needs its Info.plist key, or the app
crashes when that permission is first requested `[unverified as a general rule; verified for ATT]`.

Common keys `[unverified as a complete list]`:

```
NSCameraUsageDescription                        NSMicrophoneUsageDescription
NSPhotoLibraryUsageDescription                  NSPhotoLibraryAddUsageDescription
NSLocationWhenInUseUsageDescription             NSLocationAlwaysAndWhenInUseUsageDescription
NSContactsUsageDescription                      NSCalendarsFullAccessUsageDescription
NSRemindersFullAccessUsageDescription           NSMotionUsageDescription
NSFaceIDUsageDescription                        NSBluetoothAlwaysUsageDescription
NSLocalNetworkUsageDescription                  NSSpeechRecognitionUsageDescription
NSHealthShareUsageDescription                   NSHealthUpdateUsageDescription
NSUserTrackingUsageDescription
```

Do not treat that as exhaustive — derive the real set from what the binary links, using the grep
pair in the skill's section 1.

Guideline 5.1.1 also requires `[verified]`:

- **Data minimization** — request only data relevant to core functionality; prefer an out-of-process
  picker or share sheet over full Photos or Contacts access.
- An easy way to **withdraw consent**.
- **Paid functionality must not depend on granting data access.**
- Alternative flows for users who decline.
- **In-app account deletion** wherever account creation exists.
- Use without login where there are no significant account-based features.

Guideline 5.1.2 `[verified]`: an app **cannot require** users to enable push notifications,
location, or tracking in order to access functionality, content, use the app, or receive
compensation.
