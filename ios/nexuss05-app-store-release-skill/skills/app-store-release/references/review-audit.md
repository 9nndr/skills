# Pre-submission review audit

Use this before "Add for Review", or whenever the user asks "will Apple reject this?". It checks the **code**, the **build settings** and the **Store metadata** against Apple's App Review Guidelines, and returns evidence-based findings with fixes. It covers native Swift/Objective-C and cross-platform stacks (React Native, Expo, Flutter, Capacitor).

The guidelines change several times a year. Before trusting a rule here, check it against the current text at https://developer.apple.com/app-store/review/guidelines/, especially rules about payments and anything region-specific (EU, US, Brazil, Korea, Japan, China). Section numbers below follow Apple's structure: 1 Safety, 2 Performance, 3 Business, 4 Design, 5 Legal.

Dated rules here come from these announcements. Re-read them when a date matters:
- [Guidelines update, 16 Oct 2026](https://developer.apple.com/news/?id=92th7e5i) (2.3.14 creative assets, 2.5.19 hidden features, 3.1.1(a) links) and [the nonconsensual imagery and bait-and-switch clarification](https://developer.apple.com/news/?id=vvzx6cul)
- [Guidelines and licence update, 8 Jun 2026](https://developer.apple.com/news/?id=a233fmpw) (kid and teen safety, 1.2, 4.3, 4.5.3)
- [Social media questions in the age rating, Jul 2026](https://developer.apple.com/news/?id=tlur8uvi) · [Korea age ratings, Aug 2026](https://developer.apple.com/news/?id=oj3r9pvw)
- [Changes for apps in the EU](https://developer.apple.com/news/?id=gmws0jgp) · [Changes to iOS in Brazil](https://developer.apple.com/news/?id=dhwadr2x)

## How to run the audit

1. **Inventory.**
   - Stack: Swift / Objective-C / React Native / Expo / Flutter / web wrapper.
   - Platforms.
   - Third-party SDKs: open `Package.resolved`, `Podfile.lock`, `package.json`, `pubspec.lock`.
   - Capabilities and entitlements, `Info.plist` keys, background modes.
   - Whether there are accounts, payments, user-generated content (UGC), AI generation, kids content, health, location, VPN, gambling or crypto.
2. **Read only the sections that apply** (below). An app with no payments skips 3.1. An app with no UGC skips most of 1.2.
3. **Search the code** with the patterns in the "What to grep for" table, then **open each hit** and read the surrounding code. A match alone is not a finding.
4. **Check the metadata** in ASC (or the repo's metadata files): name, subtitle, keywords, description, screenshots, header/search art, review notes. Also confirm that Pricing and Availability has a **current price** and an **app availability** with at least one country/region (`asc-api.md` has the reads). Either one missing blocks "Add for Review": report it as **Blocked**.
5. **Report** in the format at the end, most severe first. Then offer to fix the code-level findings. Never change metadata in ASC or submit without the user's go-ahead.

### Evidence rules (avoid false alarms)
- A finding needs **evidence**: `file:line`, a plist key or a metadata field. Say what you saw.
- **Context decides several rules:**
  - **Tracking (ATT):** the prompt is needed only when data is linked across companies for advertising or measurement, or the IDFA is read. First-party analytics alone doesn't need it. Check the SDK's configuration before flagging.
  - **Payments:** whether a link or a non-IAP checkout is allowed depends on storefront, platform, the kind of goods (digital vs physical / person-to-person / reader app) and any entitlement. Establish that before flagging.
  - **Account deletion:** an in-app button that leads directly to a web page where deletion is completed is acceptable. A link to generic help text is not.
  - **Hidden features (2.5.19):** a feature flag or minified code is not evidence on its own. Trace what the flag or route turns on, and flag it only if the reviewer can't reach it or the notes don't describe it.
- If you can't verify something from the code, list it as **"needs verification"** and say what to check. Don't present it as a certain rejection.
- Don't pad the report. One clear finding beats five near-duplicates.

## Risk levels

| Level | Meaning | Typical examples |
|---|---|---|
| **Critical** | Very likely rejection, or removal later | private APIs; downloading and executing code; secrets in the binary; digital goods sold outside IAP where IAP is required; hidden features switched on after review; crypto mining on device |
| **High** | Common rejection | tracking without ATT; accounts without in-app deletion; IAP without Restore; UGC or AI generation without moderation; social login without an equivalent privacy-friendly option; crashes; broken demo account; backend not in production |
| **Medium** | Rejection or metadata change requested | vague permission texts; unneeded background modes; mentions of other platforms; "free" or prices in metadata/screenshots; custom rating prompts; thin web-wrapper apps |
| **Low** | Polish or risk reduction | missing privacy link inside the app; IPv6 untested; minor HIG issues |

## What to grep for

| Look for | Swift / Obj-C | React Native / Expo / Flutter | Guideline |
|---|---|---|---|
| Private or undocumented API | `NSSelectorFromString("_`, `perform(Selector("_`, `valueForKey:@"_`, `dlopen`, `dlsym` | native modules doing the same | 2.5.1 |
| Code downloaded and executed | `JSContext.evaluateScript` on remote strings, `dlopen` of downloaded files | `eval(`, `new Function(`; CodePush / `expo-updates` used to ship **new features** (bug fixes are fine) | 2.5.2 |
| Hidden or remotely enabled features | feature flags that unlock unreviewed functionality, kill switches that change the app's purpose, debug menus in Release | the same in JS/Dart config | 2.5.19 |
| Review detection or time bombs | checks for `sandboxReceipt`, TestFlight, Apple IP ranges or reviewer accounts; hard-coded dates (`Date()` comparisons) that unlock features | the same in JS/Dart | 2.5.19 |
| Locale used as geo-restriction | `Locale.current.region` / `regionCode` gating gambling or regulated features (needs Core Location or server-side IP) | `expo-localization`, `Platform.localeName` used the same way | 5.3 |
| Ads outside the main app | ad SDK imported in widget, extension, App Clip or notification targets | the same in extension targets | 2.5.18 |
| Pending transactions | no `Transaction.updates` listener started at launch | no purchase listener at app start | 3.1.1 |
| Over-collection in forms | phone, gender, birth date, marital status or address as **required** sign-up fields | the same in form schemas | 5.1.1 |
| Aggressive polling | timers or loops firing every ~100 ms in the background | `setInterval(…, 100)` and similar | 2.4.2 |
| Custom biometrics | face or fingerprint checks not using `LocalAuthentication` | packages that bypass `expo-local-authentication` / `local_auth` | 2.5.13 |
| Secrets in the app | `sk_live`, `-----BEGIN`, `AKIA`, `service_role`, `Bearer `, API keys in plists | `.env` values bundled into JS, `app.json` `extra` | 1.6 |
| External payments for digital goods | links to `stripe.com`, `checkout`, `paypal`, custom card forms, `SFSafariViewController` to a web shop | `Linking.openURL(...checkout...)`, Stripe/PayPal SDKs for in-app content | 3.1.1 |
| IAP basics | `Product.purchase`, `Transaction.updates`, `AppStore.sync()` (Restore) | `react-native-purchases`, `react-native-iap`, `in_app_purchase` | 3.1.1, 3.1.2 |
| Tracking | `ATTrackingManager`, `ASIdentifierManager`, ad SDKs (AdMob, Meta, AppLovin…) | `expo-tracking-transparency`, ad SDK init before ATT | 5.1.2 |
| Accounts | sign-up flows, `ASAuthorizationAppleIDProvider`, Google/Facebook SDKs | `expo-apple-authentication`, Google/Facebook sign-in packages | 4.8, 5.1.1(v) |
| Rating prompts | custom "Rate us" alerts or stars | custom modals instead of `StoreReview.requestReview()` | 5.6.1 |
| Permission texts | every `NS…UsageDescription` in Info.plist (and `InfoPlist.xcstrings`) | `app.json` → `ios.infoPlist`, Expo config plugins | 5.1.1 |
| Background modes | `UIBackgroundModes` entries vs actual use | the same in the generated Info.plist | 2.5.4 |
| Insecure network | `NSAllowsArbitraryLoads = YES` without justification | the same | 1.6 |
| Other platforms or placeholders | "Android", "Google Play", "beta", "test", "lorem ipsum", "TODO", "coming soon" in UI strings | the same in JS/Dart strings | 2.1, 2.3.10 |
| Web wrapper | a root view that is just `WKWebView` | root component is only `<WebView>` | 4.2 |
| Logs with personal data | `print`/`NSLog`/`os_log` of tokens, emails, locations in Release | `console.log` in production bundles | 1.6, 5.1 |
| Kids category | third-party analytics/ads, external links without a parental gate | the same | 1.3, 5.1.4 |
| VPN, crypto, gambling | `NEVPNManager` / Network Extension, mining code, real-money games | the same | 5.4, 3.1.5, 5.3 |

## Checklist by section

### 1. Safety
- **Kid and teen safety (introduction, June 2026).** If children or teens could use the app, system parental controls are not enough on their own. Check that the in-app experience fits the real age of its users: onboarding, discovery, messaging, ads and every UGC surface. Treat a wrong age rating or a weak age gate as a **safety** finding, not just a metadata one.
- **Objectionable content (1.1).** Context matters: naming a religion or ethnicity isn't a violation, content that demeans or intimidates a group is. Professional political satire is generally fine. Flag:
  - defamatory or discriminatory content targeting religion, race, sexual orientation, gender, national origin or other groups;
  - realistic violence against people or animals, content that encourages violence, game enemies that target only a real nation, culture, government or company;
  - encouraging illegal use of weapons, or facilitating the purchase of firearms or ammunition;
  - overtly sexual or pornographic material, including apps that generate nudity ("nudification") or "hookup" apps with pornography;
  - inflammatory religious commentary or misleading religious quotes;
  - false information and features: fake device data, prank or "trick" trackers, anonymous prank calls or SMS. "For entertainment only" doesn't excuse it;
  - content that capitalizes on recent conflicts, terrorist attacks or epidemics.
- **UGC and AI-generated content (1.2).** This covers social, UGC and AI-generation apps, even without a public feed. The app needs **all** of:
  - a way to **filter** objectionable material;
  - a way to **report** content and users, with a response **within 24 hours** that removes the content **and** ejects the offending user. Removing only the content isn't enough;
  - **blocking** that reports to the developer (into the moderation queue) and hides the blocked user's content immediately, without a refresh. Persist the block and the queue item atomically before showing success, and make retries idempotent;
  - published **contact** info;
  - terms (EULA) with zero tolerance for objectionable content and abusive users, accepted **before** registration or login, as part of a new user's flow on a fresh install. The checkbox is not pre-checked, or acceptance is an explicit button, and the app doesn't continue without it.
  - **Nonconsensual intimate imagery (Oct 2026):** moderation must **proactively prevent and remove** it, including AI-generated imagery ("nudification", face swaps of real people). Check the creation and generation flows, not just the report button.
  - **Removal without notice:** pornography, Chatroulette-style or random anonymous chat, objectification of real people, physical threats, bullying.
  - **NSFW content from a web service:** hidden by default and enabled only on the developer's website, never with an in-app toggle.
  - **Creator content (1.2.1):** treat it as UGC. Moderate it, follow 3.1.1 for payments, say clearly what needs an extra purchase, and add age restrictions where needed.
  - Failing to put safeguards in place, or not fixing violations after notice, risks a Code of Conduct violation and removal.
  - Be ready to send App Review a physical-device recording of the pre-registration EULA, reporting and blocking. Link it in the notes for future reviews too.
- **Kids category (1.3):**
  - no third-party analytics or ads, and no personal data or device information sent to third parties;
  - a **parental gate** before links out, purchases and other distractions. It must be a non-trivial adult check (e.g. arithmetic or written instructions). Entering a birth date is easy to bypass and gets rejected;
  - content appropriate for the stated age band;
  - the app must keep meeting Kids rules in **every future update**, even if the category is later deselected.
- **Physical harm (1.4):**
  - medical apps disclose the data and methodology behind their claims, remind users to consult a doctor, and attach any regulatory clearance. Claims that can't be validated are rejected;
  - no "sensor-only" readings of X-rays, blood pressure, body temperature, blood glucose or blood oxygen;
  - drug dosage calculators only from a manufacturer, hospital, university, insurer, pharmacy or another approved (e.g. FDA-cleared) entity;
  - no encouraging tobacco, vapes, illegal drugs or excessive alcohol, nothing aimed at minors, and no facilitating sales of controlled substances or tobacco (licensed pharmacies and licensed cannabis dispensaries excepted);
  - DUI checkpoints only as published by law enforcement, and never encourage drunk driving;
  - no challenges, bets or device use that put people in physical danger.
- **Developer info (1.5):** an easy way to contact the developer, with current details (support URL works). Wallet passes need valid contact info and a certificate dedicated to the brand.
- **Data security (1.6):** HTTPS with TLS 1.2 or later; secrets in the Keychain; secrets fetched from a secure backend, never hard-coded in the binary or the JS bundle.
- **Crime reporting (1.7):** apps for reporting criminal activity must involve local law enforcement, and be offered only where that involvement is active.
- **Trafficking and child exploitation (5, Oct 2026):** apps that facilitate them are removed from the App Store and blocked from alternative distribution.

### 2. Performance
- **Completeness (2.1):**
  - the final version (pre-orders included), tested on a device: no crashes;
  - no placeholder text ("Lorem ipsum", "Coming soon", "TBD") or empty screens;
  - every link works and no linked website is empty;
  - the backend is live in production;
  - a working **demo account** that stays valid for **at least two weeks** after submission, or "Sign-in required" unchecked. If a real account is impossible for legal or security reasons, a built-in demo mode that shows every feature, agreed with App Review;
  - hardware-dependent features explained in the review notes, with a video;
  - every IAP item complete, visible and working for the reviewer (2.1(b)).
  - Reviewers test on current devices (recently an iPad Air 11" (M3) and an iPhone 17 Pro Max). Test on both sizes; universal apps must work well on each.
- **Beta (2.2):** no "beta", "test", "demo" or "trial version" builds on the App Store: use TestFlight. TestFlight can't be distributed for a fee, and significant beta changes need a new TestFlight review.
- **Accurate metadata (2.3):** metadata matches the real experience and stays current.
  - Name ≤ 30 characters, unique, with no generic keyword stuffing.
  - Screenshots show the app actually running, not just a splash, login or title art. Previews are screen captures, with no device frames; narration and overlays are fine.
  - **No price information** in the name, subtitle, keywords, screenshots or previews, including text visible inside captured screens. "Free", "$0", "Gratis" and "Free trial" all count as price. Describe the value ("Unlimited access"), not the cost.
  - No other platforms, stores or competitors' names (Android, Google Play, Samsung, Huawei, Amazon Appstore, Windows, alternative marketplaces); no trademarked terms in keywords.
  - If an app promotes IAP content, it says clearly what needs a purchase. Pending transactions are handled at launch.
  - Age rating answered honestly and consistent with parental controls. Apps with social-media capabilities (a feed or similar discovery of UGC) must say so, whatever their category (see "Submission requirements" below).
  - Header and search-result art follow the same rules as screenshots: no misleading claims, no prices, appropriate content (**2.3.14**, the creative-assets guideline added in Oct 2026).
  - New or changed features are described **specifically** in the review notes and reachable by the reviewer. Generic notes get rejected.
  - **Pre-orders** must match what ships. A substantial change means starting the pre-order again.
  - Misleading marketing (impossible claims such as "virus scanners", fake prices) can lead to removal, a block on alternative distribution and termination of the developer account.
- **Hardware compatibility (2.4):**
  - iPhone apps should run on iPad whenever possible: `UIRequiredDeviceCapabilities` lists only what the app truly needs;
  - universal apps run well on iPad (layout, multitasking);
  - no excessive battery drain, heat or SSD write cycles, no unrelated background processing, no on-device crypto mining, no polling every ~100 ms;
  - never ask users to restart the device, turn off Wi-Fi or disable security features;
  - tvOS: usable with the Siri Remote or a game controller, as declared. `GCSupportsControllerUserInteraction = false` doesn't excuse a missing remote path.
- **Software requirements (2.5):**
  - only public APIs, on currently shipping OS versions;
  - no downloading or executing code that changes features. Exception: coding-education apps where the user can see and edit the source;
  - over-the-air updates (CodePush, `expo-updates`, Shorebird) only for bug fixes, never new features;
  - background modes used only for their stated purpose;
  - IPv6-only networks work;
  - web browsing uses WebKit; no deprecated frameworks (e.g. UIWebView);
  - no changing the behaviour of standard switches (volume, ringer);
  - Siri intents and shortcuts match what the app does, with no ads in the middle;
  - face-based authentication uses `LocalAuthentication` (2.5.13);
  - recording or logging user activity needs consent and a clear visual or audible indicator;
  - extensions do what they claim;
  - **ads (2.5.18):** only in the main app binary (not in extensions, App Clips, widgets or notifications), appropriate for the age rating, never targeted with HealthKit, ClassKit or kids data.
- **Hidden, dormant or undocumented features (2.5.19).** Everything the app does must be clear to App Review and to users. Shipping features that weren't in the reviewed build, or revealing them after approval (bait-and-switch), leads to removal and termination of the developer account. Obfuscation to hide features counts too. See "Feature flags and review" below.

### 3. Business
- **Business model.** If it isn't obvious, explain it in the metadata and the review notes. An unclear model slows review.
- **In-App Purchase (3.1.1).**
  - Digital content, features, subscriptions, game currencies, levels, premium content and full-version unlocks must use IAP, unless the storefront rules or an entitlement allow a link-out or alternative payment. Check the current rules for the US, EU, Japan, Korea, Brazil and others, and the permitted destinations for links (since Oct 2026 the music-streaming entitlement is part of the StoreKit External Purchase Link entitlement).
  - No unlocking with license keys, AR markers, QR codes or crypto wallets.
  - Purchased credits and currencies don't expire.
  - Gifting is allowed; refunds go only to the original purchaser. Digital gift cards are sold only through IAP.
  - Loot boxes disclose their odds **before** purchase.
  - A **Restore Purchases** button exists for non-consumables and subscriptions.
- **Subscriptions (3.1.2):**
  - a period of at least 7 days, available on all of the user's devices, with no way to pay twice for the same thing;
  - show what's included, the price per period and the renewal terms before purchase;
  - provide value that continues over time;
  - link to Terms of Use (EULA) and the Privacy Policy on the paywall and in the metadata;
  - scams and bait-and-switch subscriptions lead to removal. Carrier bundles with new data plans need Apple's approval.
- **Other purchase methods (3.1.3):** reader apps (account management), multiplatform services, enterprise sales to organizations, person-to-person services, free companion apps to paid web tools, and ad-management apps each have specific allowances. Outside the US storefront, buttons and links to other payment methods are forbidden unless an entitlement allows them. **Physical goods and real-world services** use other payment methods, not IAP (3.1.3(e), 3.1.5).
- **Crypto (3.1.5):** wallets only from organization accounts; no on-device mining (cloud mining is fine); exchanges only where licensed; ICOs and futures only from approved banks or financial institutions; no crypto offered as a reward for tasks (downloading apps, posting on social media).
- **Other business models (3.2):**
  - no paid apps that only unlock features you can't see;
  - no forcing users to rate, review or download other apps for features;
  - no artificially inflated ("rip-off") prices;
  - no binary-option trading;
  - no paid or fake reviews or chart manipulation (removal from the Developer Program).

### 4. Design
The app must keep working after approval. Apps that stop working, or that are no longer maintained, get removed.
- **Copycats (4.1):** original name, icon and UI. Don't impersonate other apps or brands, or use their trademarks without permission.
- **Minimum functionality (4.2):** more than a website in a frame, a single static page or a marketing brochure. Use native capabilities where they fit. Strong warning signs:
  - a root view that is only a web view;
  - fewer than three real screens;
  - only links, an RSS feed, a catalogue or marketing material;
  - a book or guide that belongs in Apple Books;
  - apps generated from a template or app-generation service;
  - ARKit apps that just drop a model into the scene instead of offering a rich, integrated experience.

  If the risk is real, defend it in the review notes: what a website can't do, who it's for, the non-obvious features.
- **Spam (4.3):** no several bundle IDs for the same app; no variants per city, team or client with trivial changes; no indistinguishable clones in saturated categories (dating, flashlights, sound effects, wallpapers, timers, fart and burp apps). Saturated categories need a real point of difference.
- **Extensions (4.4):** follow their specific programming guides; no marketing, ads or IAP inside extensions. Keyboards don't launch other apps and keep working without full network access.
- **Apple services (4.5):**
  - no scraping of apple.com or the App Store;
  - MusicKit only for playback the user starts, and not monetized on its own;
  - push notifications are never required to use the app, can be turned off, and aren't used for marketing without opt-in consent;
  - no spam, phishing or unsolicited messages via Push, Game Center or Live Activities (4.5.3);
  - Game Center Player IDs are shared only with Apple;
  - Apple emoji aren't used on other platforms or embedded in the binary.
- **Mini apps, chatbots, plugins, emulators, streaming games (4.7):** software offered inside the app follows every guideline: privacy (5.1), moderation (filter, report, block), IAP for digital goods. It needs consent before sharing data with each mini app, no access to native APIs without permission, an index of the content with universal links, age restrictions where needed, and a declaration to App Review.
- **Login services (4.8):** if the app uses third-party or social login for the primary account, also offer a login option that limits data to name and email, lets users hide their email, and doesn't track. **Sign in with Apple** meets this. Apps whose core isn't specific to a social network shouldn't require that network's login.
- **Apple Pay (4.9):** shows all purchase info before payment, uses the Apple Pay brand correctly, and states renewal and cancellation terms for recurring payments.
- **Built-in capabilities (4.10):** don't charge for things the system already provides: push, camera, gyroscope, iCloud storage, Apple Music access, Screen Time APIs.

### 5. Legal
The app must follow the law in **every** country where it's available.
- **Privacy (5.1):**
  - a privacy policy URL in ASC **and** reachable inside the app. It says what is collected, how and why, which third parties receive it (with the same protections), how long it's kept, how to delete it, and how to withdraw consent;
  - App Privacy answers match reality;
  - explicit consent before collecting or sharing data, even anonymous data; no covert collection of passwords or other private data; no building profiles from sources the user didn't give you without consent;
  - data minimization: only what the core feature needs. Phone, gender, birth date, marital status or address are **optional** unless the core truly needs them;
  - **specific permission texts** that explain the user benefit ("for app functionality" isn't enough), requested in context, only when needed;
  - pre-permission screens have one neutral button ("Continue") that opens the system prompt, never "Allow" or "Enable", and no fake system dialogs. After a denial, explain what doesn't work and link to Settings; respect the user's choice;
  - **in-app account deletion** (5.1.1(v)); with social login, a way to revoke the credentials and stop the data exchange from inside the app. Social tokens are used only to connect to that service while the app is in use;
  - no tracking without ATT; no repurposing data for another purpose, no hidden profiles, no mass contact of users' contacts;
  - health, fitness, HomeKit and ARKit depth data never used for marketing or data mining;
  - health research needs informed consent (from parents for minors) and approval by an independent ethics board;
  - kids' data: COPPA/GDPR compliant, and a privacy policy is mandatory when any of it is shared.
- **Regulated fields:** banking, health care, gambling, legal cannabis, air travel and crypto apps must come from a legal entity (an organization account), not an individual developer. Cannabis apps are geo-restricted to legal jurisdictions.
- **Intellectual property (5.2):** you own or license all content, music, fonts, images and brand names. Apple trademarks only as permitted (e.g. "for iPhone"): no Apple device silhouettes in the icon, no Apple product or service names in the app name ("iPhone Cleaner", "My iCloud Backup"), no claims like "the best app on the App Store", and screenshots show the app on a device without glorifying Apple's logo; no confusing representations of Apple; no Apple emoji in the app, extensions or keyboards; iTunes/Apple Music previews only to promote the music, not as entertainment; "Editor's Choice" and similar badges are Apple's to give.
- **Gaming, gambling, lotteries (5.3):** real-money gaming needs licensing, must be free on the Store, and must be **really** geo-restricted (Core Location or a server-side IP check; `Locale.current` isn't enough). Sweepstakes and contests need official rules inside the app, a statement that Apple isn't a sponsor or involved, and must be sponsored by the developer. No card counters.
- **VPN (5.4):** `NEVPNManager` / Network Extension and an organization account. Before any purchase or use, an on-screen statement of what data is collected and how it's used. No selling, using or disclosing data to third parties for any purpose, and the privacy policy commits to this. Licence information in the notes where a country requires it. Parental controls and content blocking from approved providers aren't a 5.4 violation on their own.
- **MDM (5.5):** only for businesses, schools and governments; no selling or disclosing any data to third parties; analytics only to improve the MDM app itself.
- **Developer conduct (5.6):**
  - honest reviews and no manipulation of charts, search or referrals;
  - **ratings requested only via the system API** (`StoreKit` `requestReview`), never a custom prompt;
  - respectful replies to customer reviews and to App Review;
  - no fraud, rigged prices or features that are never delivered, inside or outside the app. Excessive refund requests and review patterns are monitored;
  - accurate developer information;
  - respond to App Review in good faith.

## Submission requirements that block before review

These aren't judged by a reviewer: the upload or submission fails outright. Verify the dates and details on Apple's news page.
- **Current SDK.** Since 28 April 2026, builds must use the iOS/iPadOS 26 SDK or later (tvOS, visionOS and watchOS 26 likewise). An old Xcode fails at upload, not at review.
- **Age rating.** Answer every question honestly.
  - **Social media questions** (required since September 2026). A social media capability is the ability to redistribute, amplify or interact with UGC through a feed or similar discovery. Apps that have it get the Social Media descriptor and fall in the Social Media Time Allowance category, whatever their App Store category. If those features are off for users under 13, the app isn't in that category for them.
  - **Korea:** since August 2026, some mild descriptors move a rating from "All" to 12+.
  - **Vietnam:** a local rating (00+, 12+, 16+, 18+) derived from the questionnaire.
  - Declaring **loot boxes** raises the rating to 18+ in Brazil and 16+ in Australia.
- **Regulated medical device status** in App Store Connect, for apps distributed in the EEA, UK or US when (a) the primary or secondary category is Health & Fitness or Medical, or (b) the age-rating answers declare frequent medical or treatment information. Required for new apps since 26 March 2026; existing apps must answer by early 2027, or their updates are blocked. Answer "No" if the app isn't a medical device.
- **Foldable iPhone (iPhone Duo) screenshots** become required for every submission from **April 2027** (`store-assets.md`).
- **Age-assurance laws.** If the app may have minor users:
  - **Texas** (from 4 June 2026), **Utah**, **Louisiana:** parental consent for downloads, purchases and significant changes. Read the age range with the **Declared Age Range API**, and use the **PermissionKit** significant-change API for major updates;
  - **Brazil, Australia, Singapore:** 18+ apps are blocked for adults whose age isn't confirmed;
  - **Australia:** under-16s may not open social media accounts (since 10 December 2025). Use the Declared Age Range API and say so in the description.
- **Privacy manifest.** `PrivacyInfo.xcprivacy` is needed whenever the app **or any SDK** touches required-reason APIs. Most apps qualify indirectly through analytics or crash SDKs. Common reasons: `UserDefaults` → `CA92.1`; file timestamps → `C617.1` or `DDA9.1`; system boot time → `35F9.1`; disk space → `E174.1` or `85F4.1`. Pick the code that matches the real use.

## Checklists by app type

Run the universal checks first, then every list that matches the app.
- **AI / generative AI:**
  - **Third-party AI consent (5.1.2(i)).** Before the first request that sends prompts, photos, voice or documents to an external model, show a consent screen that **names the provider** and the data sent, with an explicit action, and keep a way to withdraw consent later (a Settings toggle).
    - A request proxied through your own backend still counts as third-party.
    - On-device Apple models don't count.
    - Name the provider in the privacy policy and in App Privacy "Data shared".
    - Grep for provider endpoints and SDKs (`api.openai.com`, `generativelanguage.googleapis.com`, `api.anthropic.com`, `openrouter.ai`, Firebase AI / Vertex) and for the consent gate.
  - If the user declines consent, the rest of the app stays usable.
  - **No provider names** (OpenAI, ChatGPT, GPT, Gemini, Claude, Anthropic, Midjourney, DALL·E, Copilot) in the app name, icon or keywords without the trademark owner's permission, in any storefront.
  - No false claims (e.g. an "AI doctor" without a medical disclaimer). Describe the AI features specifically in the review notes; no capabilities that appear only after approval (2.5.19).
  - **Moderation** of generated content (see 1.2): output filtering, a report button, user blocking, published contact info, and proactive prevention of nonconsensual intimate imagery (nudification, face swaps).
  - Chatbots, plugins and mini apps not in the binary follow 4.7.
  - **China mainland.** Brand names of foreign AI services (ChatGPT, OpenAI, Gemini, Claude, Midjourney, DALL·E…) and unlicensed generative features (no MIIT licence) are not allowed, in the metadata or inside the app. Apple checks **every** locale visible in China, not just Chinese. Either remove the names and features for that storefront, or exclude China.
- **Subscriptions / IAP:**
  - The purchase screen shows the subscription's **title, length and price** (and the price per unit where relevant), plus **tappable links** to the Privacy Policy and the Terms of Use (EULA).
  - The **billed amount** is the most prominent price on the paywall. A derived "per month" figure, or the trial wording, must be visually secondary (size, weight, colour, position).
  - Trial length, what ends with it and what is charged afterwards are clear.
  - **Terms of Use and Privacy Policy links in both** the App Store description (or the EULA field) **and** the in-app purchase screen. A missing link in either place is its own rejection.
  - Upgrades and downgrades are easy, and users can't subscribe twice to the same thing by mistake.
  - Moving to a subscription model doesn't take away features users already paid for.
  - Restore Purchases.
  - Every IAP product can be found by the reviewer, or is explained in the notes (2.1(b)).
- **Social / UGC:**
  - filtering, reporting with a 24-hour response, immediate blocking, a contact method and terms accepted before registration (1.2);
  - content removed after notice. Not fixing it risks a Code of Conduct violation;
  - the social-media age-rating questions answered (see above), and Australia's under-16 rule handled;
  - social login comes with Sign in with Apple or an equivalent; don't ask for name or email after Sign in with Apple; allow use without a social login if the core isn't specific to that network; in-app account deletion;
  - be ready to send a screen recording of reporting and blocking.
- **Kids category:**
  - no third-party analytics or ads;
  - non-trivial parental gates before links, purchases and settings;
  - age-appropriate content;
  - COPPA/GDPR-K compliant privacy policy; no personal data or device information to third parties;
  - "For Kids" and "For Children" are reserved for the Kids category. Outside it, the name, subtitle, icon, screenshots and description can't suggest that children are the main audience;
  - once in Kids, stay compliant in every update, even after leaving the category.
- **Health & fitness:**
  - claims backed by data and methodology; disclaimers to consult a doctor;
  - no diagnosis from sensors alone (X-ray, blood pressure, glucose, SpO2);
  - **HealthKit:** only for health and fitness, integrated with the Health app, with a permission for each data type; never write false data; health data never stored in iCloud, used for ads or data mining, or sold (5.1.3);
  - health-care apps come from a legal entity; research needs informed consent and ethics-board approval;
  - regulated medical device status set;
  - the clearance (e.g. FDA) linked in the review notes where applicable.
- **Games:**
  - loot box odds shown before purchase, currencies that don't expire, Restore; the age-rating effect of loot boxes (Brazil 18+, Australia 16+);
  - no enemies that target only a real race, culture, government or company; honest violence rating;
  - no real-money gambling without a licence and real geo-restriction;
  - no drinking games or low-effort clones;
  - screenshots show gameplay, not just title art;
  - Apple TV: playable with the Siri Remote, or the notes say a controller is required;
  - streaming games are downloaded from the App Store and don't make users pay twice; moving to a subscription doesn't remove content already bought;
  - HTML5 mini games, game streaming and emulators follow 4.7;
  - Game Center not used for spam.
- **macOS (2.4.5):**
  - sandbox on (App Store), with the right APIs for other apps' data;
  - one self-contained bundle built and packaged with Xcode, with all localizations in it;
  - **every entitlement justified**, since Apple asks about each one: `network.server`/`network.client`, Downloads access, `files.user-selected.*`, and especially `com.apple.security.temporary-exception.*`, which gets extra scrutiny;
  - no auto-launch at login, helpers or launch agents without consent; no processes left running after quit; no automatic Dock or desktop shortcuts;
  - no downloading kexts or extra code; no root privileges or `setuid`;
  - no licence screen or key at launch, no copy protection;
  - updates only through the Mac App Store; no obsolete technologies (e.g. Java).
- **Crypto & finance:**
  - wallets from an organization account; no mining on device;
  - exchanges, wallets and trading need licences in every jurisdiction served; no binary options or CFDs without one;
  - **loans:** APR at most 36% **including** all costs and fees, no requirement to repay in full within 60 days, and every term (APR, due date) disclosed;
  - **NFTs:** sold through IAP; owning one doesn't unlock features; browsing others' collections without external purchase links (except the US storefront);
  - no promoting unregistered securities;
  - a privacy policy that covers financial data.
- **VPN:**
  - Network Extension APIs and an organization account;
  - an on-screen statement of what data is collected, before any purchase or use;
  - no data sold, used or shared with third parties for any purpose;
  - licence information in the review notes for countries that require it.

## Entitlements and capabilities audit

List what the app declares and match each item to real code. Apple asks you to justify, or remove, anything unused.
```bash
find . -name "*.entitlements" -not -path "*/build/*" -not -path "*/.build/*" -exec plutil -p {} \;
/usr/libexec/PlistBuddy -c "Print :UIBackgroundModes" path/to/Info.plist
```
Match them with the code:

| Entitlement / mode | Look for |
|---|---|
| `aps-environment` | push registration code |
| HealthKit | `HKHealthStore` |
| iCloud | `CKContainer` / `NSUbiquitous…` |
| App Groups | shared `UserDefaults(suiteName:)` or container use |
| background `location` | `allowsBackgroundLocationUpdates` |
| background `audio` | playback that continues in the background |
| `fetch` / `processing` | `BGTaskScheduler` |
| macOS `network.server` | a listener (`NWListener`…) |

Remove what isn't used. For the rest, explain in the review notes why it's needed.

## Sign in with Apple details

- Use the standard button (`ASAuthorizationAppleIDButton`, or the platform package's official button), and don't hide it below the other login options.
- Don't ask again for the name or email that Sign in with Apple already provided.
- Accept relay addresses. Apple's private relay domains change over time (e.g. `privaterelay.appleid.com` and newer `private.icloud.com` addresses), so never hard-code a single domain check.
- Handle credential revocation (the app should notice and sign out).

## Feature flags and review

Remote flags are allowed, but every feature a flag can turn on must be **in the reviewed build**, **reachable by the reviewer**, and **described in the review notes**, including how to enable it (2.5.19). Ship what was reviewed.
- Never detect the review environment (sandbox receipts, TestFlight, Apple IP ranges, reviewer accounts) in order to hide or change behaviour. Remove any such logic.
- No hard-coded dates that unlock features later.
- No obfuscation used to hide what a feature does.

Any of these is treated as bait-and-switch and can end the developer account.

## Review notes for a new app or a major version

Apple expects six parts. Missing ones are a frequent cause of "Information Needed" or a rejection under 2.1.
1. **Screen recording on a physical device.**
   - It starts at app launch and walks through the core flow.
   - Include whichever of these the app has: sign-up/login **and account deletion**, purchases or subscriptions, UGC reporting and blocking, and every permission prompt.
2. **Purpose:** the problem the app solves and for whom.
3. **Access:**
   - demo credentials valid for at least two weeks, or "no login needed";
   - steps to reach non-obvious features;
   - every feature flag and how to enable it;
   - specific descriptions of new or changed features. "Bug fixes and improvements" is not enough.
4. **External services** used for core functionality: auth, payments, AI providers (and where the AI consent appears), analytics, storage, data providers.
5. **Regional differences**, or a statement that the app works the same everywhere.
6. **Regulated industries:** licences or clearances for health, finance, gambling, VPN, insurance, legal.

Fill-in template (English; paste into Review Information → Notes, or `fastlane/metadata/review_information/notes.txt`). Delete what doesn't apply and keep it under 4000 characters:
```
1. SCREEN RECORDING
Recorded on a physical <device model>: <link, or "attached">.
Shows: launch and onboarding; <core feature 1>; <core feature 2>; <sign-up, login and account deletion>; <purchase or subscription>; <posting UGC, reporting and blocking>; <permission prompts>.

2. PURPOSE
Problem: <what it solves>. For: <target audience>. Value: <why it's useful>.
Requires: <accessory or hardware, sold separately> | Nothing beyond the device.

3. ACCESS
1) <step-by-step path to the main features>
2) <setup or configuration needed>
Demo account: <username> / <password> (valid until <date, at least two weeks after submission>).
Feature flags: <flag: what it enables, how to turn it on> | None.

TESTING WITHOUT <HARDWARE / SECOND DEVICE>   ← only if relevant
What can be skipped, what still works, what is expected to fail.

4. EXTERNAL SERVICES
- <Service, e.g. Firebase Auth>: <purpose, e.g. user authentication>
- <AI provider>: <feature>. Consent screen: <where it appears>.

5. REGIONAL DIFFERENCES
The app works the same in every region. | <Country/region>: <difference>.

6. REGULATED INDUSTRY
<Licence or clearance>: <details or link>. | Not applicable.

PRIVACY AND PERMISSIONS
Where data lives, encryption, retention; each permission and why.
```
Never put real user data in the notes. The demo password is a test credential the user creates for the reviewer.

## Fix, then re-check

- After each fix, re-run the checks it affects and mark it resolved only when they pass.
- Safe automatic fixes:
  - trimming metadata over the length limits (show current vs maximum);
  - removing competitor or platform names from metadata;
  - adding the missing Terms/Privacy links.
- Visual or UX fixes (paywall hierarchy, screenshots) need the user's review: describe the change and let them approve it.
- To audit metadata without the browser, pull it into files first, using the ASC API, fastlane `deliver download_metadata`, or the community `asc` CLI (`asc metadata pull`). Grep across **all** locales.

## Report format

Start with a one-line verdict: **"Ready"**, **"Ready after N fixes"**, or **"Blocked"**. Then one table per risk level that has findings:

| # | Guideline | Finding | Evidence | Fix |
|---|---|---|---|---|
| 1 | 5.1.1(v) | Account creation without in-app deletion | `Sources/Auth/SignUpView.swift:42` creates accounts; no deletion path found in Settings | Add "Delete account" in Settings that calls the backend deletion endpoint and signs out |

Then:
- **Passed:** one line per area that was checked and is clean, so the user sees what was covered.
- **Needs verification:** things you couldn't confirm from the code, each with what to check.
- **Metadata:** findings on name, subtitle, keywords, screenshots, header/search art and review notes.
- **Not applicable:** sections skipped and why. Keep it to one line.

Offer to apply the code fixes. Re-run only the affected checks afterwards.

## When this guide gets something wrong

If a finding turns out to be a false alarm, a real rejection was missed, a rule is outdated, or a fix was wrong, **offer once** to draft a feedback issue for the skill's maintainers. Rules:
- Ask first. If the user says no, don't ask again in this session.
- Show the full title and body before sending anything.
- Never include the user's code, app name, bundle ID, file paths or credentials, unless the user writes them in themselves.
- Include:
  - the category (false positive, missed rejection, outdated rule, wrong fix, missing coverage, too noisy);
  - the guideline number;
  - what the skill said;
  - what should have happened;
  - today's date.
- Send only after explicit approval, with `gh issue create --repo Nexuss05/app-store-release-skill --title "[Feedback] <category>: <summary>" --body "..."`, or give the user the "New issue" link to file it themselves.
