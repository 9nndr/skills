# First store submission

Start with the account and testing gates. A missing agreement, verification, or testing window can block a submission even after the binary is ready. Check the live console for the specific app, account type, and target markets. Use [platform gates](platform-gates.md) for SDK deadlines, declarations, permissions, and country requirements.

## Set up the store account

| Gate | App Store | Google Play |
| --- | --- | --- |
| Account | Confirm developer membership, access to the right team, and current agreements. If selling the app or subscriptions, check paid agreements and any required tax and banking details. | Confirm Play Console access and any outstanding identity, organization, or device verification. If selling the app or subscriptions, check the payments setup. |
| App record | Register the explicit App ID and create the App Store Connect record before uploading. Confirm the bundle ID and signing team. | Create the app record and confirm the intended package name from an independent source. Match release signing and enroll in Play App Signing as required for the app. |
| Testing access | Confirm the TestFlight group and whether external beta review applies. | Check which tracks are available and whether the account needs production access. For eligible newer personal accounts, the current requirement is at least 12 testers continuously opted in to a closed test for 14 days before applying. Check the app dashboard and plan for the application review. |

[Apple app setup](https://developer.apple.com/help/app-store-connect/create-an-app-record/add-a-new-app/) · [Apple signing](https://developer.apple.com/help/account/provisioning-profiles/create-an-app-store-provisioning-profile/) · [Play app setup](https://support.google.com/googleplay/android-developer/answer/9859152) · [Play testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465)

## Build and install the candidate

1. Run the config check and confirm current Apple upload SDK or Google Play target API requirements. Build the correct signed artifact using [the EAS runbook](expo-release.md).
2. Verify identifiers, version, and signing on the exact candidate. Use the intended testing destination. For a first Google Play upload, current EAS Submit supports an internal testing release after the app record and Google service account are set up. If the installed CLI or account requires a manual upload, use the Play Console. [Expo Android submission](https://docs.expo.dev/submit/android/)
3. Install from TestFlight or the Play testing track on a supported physical device. Open the app as a new user and complete the core flow. Verify sign-in, purchases, restore, account deletion, permissions, and links wherever relevant. Confirm there is no rating request during first launch or onboarding if the app asks for ratings. For a production-access application, save tester feedback and what you changed.

[Apple upload requirements](https://developer.apple.com/news/upcoming-requirements/) · [Google Play target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)

## Complete the review submission

Run the [review readiness checklist](review-readiness.md) for support and legal pages, paywall disclosures and cancellation, reviewer access, rating prompt timing, and device behavior. Record which checks apply to this app.

| Gate | Evidence to record |
| --- | --- |
| Listing | Complete required metadata, screenshots, age or content rating, languages, and availability. Verify live support, privacy, and applicable terms links. Check every required asset slot in the console. |
| Privacy and policy | Match the binary and its SDKs to App Privacy or Play Data safety answers. Complete applicable declarations such as export compliance, ads, target audience, or sensitive permissions. Check additional requirements for the app category and markets. |
| Reviewer access | Provide stable access to restricted features, concise review steps, and any required sample data or hardware instructions. Enter credentials in the store's reviewer fields. |
| Accounts | If users can create an account, verify the applicable deletion paths and store disclosures. Check Apple in-app deletion and Google's in-app and web deletion requirements where applicable. |
| Paid features | Verify products, prices, and subscriptions in the store and test purchase and restore on the candidate. On Apple, check which first IAPs or subscriptions need to accompany the app version. If using RevenueCat, check the expected entitlement and any webhook-dependent access. |
| Release settings | Select the exact processed build, resolve console errors, choose availability and release timing, and confirm the destination. Review submission is its own action. |

Use [store evidence](store-evidence.md) for checks on the shipped binary, screenshots, and RevenueCat. Once the submission is sent, check the official review status. If the store requests changes, record the specific issue and verify the fix on the resubmitted candidate.

[Apple review guidelines](https://developer.apple.com/app-store/review/guidelines/) · [Apple reviewer access](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review) · [Apple IAP submission](https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-in-app-purchase/) · [Google Play app content](https://support.google.com/googleplay/android-developer/answer/9859455) · [Google Play account deletion](https://support.google.com/googleplay/android-developer/answer/13327111)


## Publish and verify

1. Decide when and where the app should go live before sending it for review. Apple offers manual release, release after approval, or an earliest automatic release date, subject to the app's release setup. Apple phased release and Google Play staged rollouts are for updates. Google Play managed publishing is unavailable for an app's first publication. Check the production countries and console status before submitting.
2. After publication, check the listing in the intended countries, including the live version, pricing, support and privacy links. Verify a fresh install from the public store and a core flow against production. If the app sells access, verify the configured products and existing subscriber access as applicable.
3. Check launch health by build version, including crashes, Android ANRs, backend failures, and purchase or sign-in errors relevant to the app. Agree who responds and which mitigation is available. Pausing an update rollout does not undo installed binaries. If using EAS Update for a fix, confirm the affected build's channel and compatible runtime. Rebuild for native fixes.

[Apple release timing](https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/select-an-app-store-version-release-option/) · [Apple phased updates](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases) · [Google Play staged updates](https://support.google.com/googleplay/android-developer/answer/6346149) · [Google Play publishing controls](https://support.google.com/googleplay/android-developer/answer/9859654) · [Android vitals](https://support.google.com/googleplay/android-developer/answer/9859174) · [Expo runtime versions](https://docs.expo.dev/eas-update/runtime-versions/)
