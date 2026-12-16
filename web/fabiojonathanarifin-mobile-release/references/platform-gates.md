# Platform gates

Use this alongside the [first-release sequence](first-release.md). Start from the app's platforms, countries, account type, audience, features, and dependencies. Match each relevant row to evidence from the current store console, exact binary, or supported device. For a deadline that can change, use the rule that applies on the planned submission date.

## App Store

| Check | Evidence |
| --- | --- |
| Upload compatibility | Check Apple's minimum SDK and Xcode requirements for the planned upload. Confirm the actual toolchain, supported OS and device families, distribution signing, and capabilities on the archive. |
| Encryption | Answer the export compliance questions using the app and its dependencies. Verify the build's encryption status and attach required documentation before TestFlight review or App Review. Confirm any encryption setting in the built plist reflects that determination. |
| Third-party SDKs | Match the shipped SDK list against Apple's privacy manifest and binary SDK signature requirements. Check required-reason API uses and compare the archive's privacy report with App Store Connect disclosures. |
| Rating and rights | Complete the current age-rating questionnaire using all reachable content and features, including user content and in-app controls. Confirm distribution rights for third-party content and any review evidence needed to demonstrate those rights. |
| Country availability | Complete requested trader status and verification. Check each planned storefront for missing forms, tax information, age ratings, or local filings, such as ICP and game approvals if applicable in China mainland. |

[Apple upload requirements](https://developer.apple.com/news/upcoming-requirements/) · [Export compliance](https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance) · [SDK requirements](https://developer.apple.com/support/third-party-SDK-requirements/) · [Age ratings](https://developer.apple.com/help/app-store-connect/manage-app-information/set-an-app-age-rating/) · [EU trader requirements](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements) · [Regional availability statuses](https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/)

## Google Play

| Check | Evidence |
| --- | --- |
| Android bundle | Confirm the target API, supported devices and architectures, signing certificates and upload key, and the bundle's 16 KB page-size compatibility where required. If the app ships native libraries, check their alignment and test a release install on a 16 KB device or emulator where available. |
| Billing SDK | If the app uses Play Billing, verify the library version in the actual build, including when a subscription SDK brings it in. Check the current submission deadline for that version and verify purchase restoration and subscription management in a Play-installed build. |
| App content declarations | Review every required App content item, including Data safety, ads, app access, target audience, content ratings, Health apps, and Financial features as shown in the console. Complete forms even when they require a declaration that the app has no such feature. |
| Restricted permissions | Inspect the merged release manifest for restricted permissions introduced by the app or a dependency. Verify that each is needed and that declarations, reviewer instructions, and demonstration videos are present where required. Check whether a system picker can replace broad media permissions. |
| Device lab | If the pre-launch report is available, review its stability, performance, compatibility, and accessibility findings. Provide review-safe access when the crawler needs it. Record dispositions for findings that affect supported devices and flows. |

[Target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878) · [16 KB page sizes](https://developer.android.com/guide/practices/page-sizes) · [Play Billing deadlines](https://developer.android.com/google/play/billing/deprecation-faq) · [Play app content](https://support.google.com/googleplay/android-developer/answer/9859455) · [Health declaration](https://support.google.com/googleplay/android-developer/answer/14738291) · [Financial features](https://support.google.com/googleplay/android-developer/answer/13849271) · [Permissions declarations](https://support.google.com/googleplay/android-developer/answer/9214102) · [Pre-launch report](https://support.google.com/googleplay/android-developer/answer/9842757)

## Feature-specific checks

Check the policy and console path for your app category. Children and families, healthcare, finance, gambling, user-generated content, AI, and hardware integrations may require different declarations, evidence, safeguards, or distribution restrictions. Check the rules for each target store and country. Link the relevant rule in the release report when a feature adds a review gate.

For the installed candidate, exercise features that use accessibility or device capabilities. Check critical paths with relevant assistive settings, such as VoiceOver or TalkBack and larger text, including onboarding, sign-in, checkout, and support. Record the device, OS, locale, and feature tested.

[Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) · [Google Play Developer Program Policy](https://support.google.com/googleplay/android-developer/answer/18265346)
