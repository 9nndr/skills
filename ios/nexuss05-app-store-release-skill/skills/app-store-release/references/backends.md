# Backends and services: getting them production-ready

Whatever the backend, App Review installs the **release build** and uses it against **production**. A backend still pointing at development, missing schema, or blocked by rules is the most common reason a "working" app gets rejected under guideline 2.1 (app completeness).

Before every submission:
- the release build talks to production;
- production has the latest schema or rules;
- a fresh install on a clean device can sign up, sync and receive pushes;
- the App Privacy answers match what the backend actually stores.

## CloudKit

- **Two environments.** Development (debug builds) and Production (TestFlight and App Store builds).
  - Records created in Development never appear in Production.
- **Deploy the schema** in the CloudKit Console: container → Schema → **Deploy Schema Changes…** → review → Deploy.
  - This is irreversible: record types and fields can't be removed from Production afterwards. Let the user click it.
  - Then open `…/environments/PRODUCTION/types` and check that every record type exists with the same field count as Development. Also check the security roles.
- **Indexes:**
  - only `CKQuery` (predicate queries and sorts) needs queryable/sortable indexes;
  - `recordName` must be queryable for "all records" queries;
  - zone-change fetches (`recordZoneChanges`) and `CKDatabaseSubscription` need none.
  - Missing indexes fail only in Production.
- **Entitlements:**
  - `com.apple.developer.icloud-container-identifiers`;
  - `icloud-services = CloudKit`;
  - `aps-environment` set to production in release builds, for subscriptions and silent pushes. Automatic signing handles it.
- **Automating the schema:** `xcrun cktool` can export, import and reset the **Development** schema using a management token (`xcrun cktool save-token`). The Production deploy itself stays in the Console.
- **Sharing (`CKShare`):** test a share with two different Apple IDs on a TestFlight build before review.
- **App Privacy:** data stored only in the user's own iCloud and not readable by the developer can usually be declared as **not collected**. If the app also has a backend or analytics, declare those.

## Firebase (Auth, Firestore, Storage, Messaging, Analytics, Crashlytics)

- **Projects.** Use separate Firebase projects or apps for dev and prod, chosen per build configuration (e.g. two `GoogleService-Info.plist` files copied by a build phase).
  - The plist is not a secret, but restrict the API key to the bundle ID in Google Cloud.
- **Security rules.** Production must not use test-mode rules (`allow read, write: if true`). Deploy them with `firebase deploy --only firestore:rules,storage`, then test with the Rules Playground or the emulator.
- **App Check** (App Attest provider) blocks traffic that isn't from the real app. Enforce it after a TestFlight round.
- **Push (FCM):**
  - upload an **APNs Auth Key (.p8)** with its Key ID and Team ID in Firebase → Project settings → Cloud Messaging;
  - enable Push Notifications plus "Remote notifications" background mode in the app.
- **Privacy:**
  - Analytics and Crashlytics **collect data**. Declare identifiers, usage data and diagnostics in App Privacy, linked or not linked as appropriate.
  - Include the Firebase SDK privacy manifests (recent SDK versions ship them).
  - If you use ATT for ads, ask before tracking.
- **Account deletion:** with Firebase Auth accounts, the app must offer in-app account deletion (guideline 5.1.1(v)). That means deleting user data too, e.g. with a Cloud Function.

## Supabase (Postgres, Auth, Storage, Edge Functions)

- **Keys:**
  - the **anon/publishable key** goes in the app;
  - the **service_role key never ships** in the app or in git.
- **Row Level Security ON** for every table exposed to the client, with policies per operation. Test as an anonymous and as a logged-in user.
- **Migrations:** `supabase db push` (or the CI flow) to the production project. Never edit prod tables by hand without a migration.
- **Auth redirects:** add the app's URL scheme / universal link to the allowed redirect URLs. Configure Sign in with Apple (Services ID, key, team) if offered.
- **Storage:** private buckets, signed URLs, size limits.
- **Account deletion** is required (5.1.1(v)). Implement it as an Edge Function using the service role on the server side.

## Your own server or serverless (Vercel, Cloudflare Workers, AWS, Fly, Render…)

- **Environments.**
  - Base URL per configuration via `.xcconfig` (e.g. `API_BASE_URL`) and read from Info.plist. Release must point to production.
  - **HTTPS only**: App Transport Security blocks plain HTTP. Avoid ATS exceptions unless they're justified in review notes.
- **Secrets** live in the platform's environment variables (`vercel env add`, `wrangler secret put`, AWS SSM), never in the app binary.
  - Anything shipped in the app is public: API keys that cost money must be proxied through the server.
- **Before review:**
  - production is deployed and its health endpoint answers;
  - rate limits won't block the reviewer;
  - logs are on;
  - the server stays up during review (days, not hours).
- **Demo account:** if login is required, create a working reviewer account with data in it and put the credentials in App Review Information.
  - It must not expire, must not need 2FA or SMS, and must not be region-locked.
- **Backward compatibility:** old app versions keep calling the API after release. Version the API or keep fields additive.

## Push notifications (APNs, any backend)

- **APNs Auth Key (.p8).** Create it in developer.apple.com → Keys, and note the Key ID and Team ID. One key works for all apps and for both environments.
  - Download it once and keep it secret.
- **Sandbox vs production.** Debug builds get **sandbox** tokens; TestFlight and App Store builds get **production** tokens. Send to the matching APNs host (`api.sandbox.push.apple.com` vs `api.push.apple.com`).
  - A "BadDeviceToken" error usually means the wrong host.
- **Entitlement and capabilities:** `aps-environment` in the entitlement; Push Notifications capability; Background Modes → Remote notifications for silent pushes.
- **Notification Service Extension** (rich or decrypted notifications) needs its own bundle ID under the app's, and the same app group if it shares data.
- **Review rules:**
  - no marketing pushes without opt-in;
  - pushes must not be required for core functionality;
  - say in the review notes how to trigger one.

## In-App Purchases and subscriptions (StoreKit)

- **Agreements first.** The **Paid Apps agreement** plus banking and tax forms must be active (ASC → Business). Otherwise products stay "Missing Metadata" and purchases fail in review.
- **Create products in ASC:**
  - product ID, type, price, localized display name and description;
  - a **review screenshot** of the paywall;
  - review notes.

  The first IAPs must be **submitted together with an app version**: select them in the version's "In-App Purchases and Subscriptions" section.
- **Subscriptions:**
  - put them in a subscription group with level order;
  - localize the group name;
  - optionally add intro offers.
- **Paywall rules (3.1.1, 3.1.2):**
  - show price, period and what's included;
  - a **Restore Purchases** button;
  - links to Terms of Use (EULA) and the Privacy Policy;
  - no external purchase links unless the current entitlements allow them.
- **Testing:** use a StoreKit configuration file in Xcode for local tests, then Sandbox testers (ASC → Users and Access → Sandbox) on TestFlight.
- **Server side** (optional): App Store Server API and App Store Server Notifications v2 for entitlement state. Verify JWS transactions.
- **Free apps** with no IAP can skip all of this. They still need the price set to Free **and** availability set up in Pricing and Availability: neither is applied by default (see "Pricing and Availability" in §3 of the playbook).

## Accounts and sign-in

- **Sign in with Apple** is required if the app offers third-party or social login (guideline 4.8), unless an exception applies.
- **In-app account deletion** is required whenever accounts can be created (5.1.1(v)).
- **Review access:**
  - if a login wall exists, provide a demo account;
  - if there are no accounts, uncheck **"Sign-in required"** in App Review Information.
- **Passkeys / Associated Domains:** host `/.well-known/apple-app-site-association` with the `webcredentials` and `applinks` entries. It is served over HTTPS without redirects.

## Other common services (quick checks)

- **HealthKit, HomeKit, CarPlay, Family Controls, critical alerts, NFC, and similar** need the matching capability. Some need **Apple approval**: request it early, because it can take days or weeks.
- **Maps / location:** usage strings for "when in use" and "always". Background location must be justified in the review notes.
- **Analytics and crash SDKs** (Sentry, Mixpanel, TelemetryDeck…): declare the data collected in App Privacy and include their privacy manifests.
- **Ads:** ATT prompt before tracking. Declare tracking. SKAdNetwork IDs in Info.plist.
- **AI / LLM features:**
  - moderate user-generated content;
  - provide a report mechanism if users share content;
  - disclose third-party AI processing in the privacy policy.
  - For China mainland distribution, generative-AI apps need extra filings: exclude China unless they're ready.
