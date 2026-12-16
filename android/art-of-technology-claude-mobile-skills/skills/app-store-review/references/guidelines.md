# The guideline sections that generate rejections

Every quotation and paraphrase below is `[verified]` from
`https://developer.apple.com/app-store/review/guidelines/`, read on **2026-08-05**. The
*commentary* under "What to do" is judgement, not Apple text.

---

## 2.1 App Completeness

**What it says.** Submissions must be final versions with all metadata and **fully functional
URLs**. Remove placeholder text and empty websites. **Test on-device for bugs and stability.**
**Include demo account information and ensure backend services are live and accessible during
review.** If a demo account is impossible for legal or security reasons, a **built-in demo mode is
allowed only with prior Apple approval**, and it must exhibit full features and functionality.
Incomplete bundles and crashing binaries are rejected. In-app purchases must be complete, up to
date, visible to the reviewer, and functional. **App Review Notes must explain non-obvious features
and IAPs, with supporting documentation.**

**What to do.**

- Put the demo account in the structured **Sign-in required** fields, not buried in Notes.
- Keep every backend the app talks to alive for the whole review window, including staging if that
  is what the demo account points at. A backend that sleeps on a free tier is a rejection.
- Run the exact archived build on a physical device. A simulator-only pass misses signing,
  entitlement, and permission failures that only exist on device.
- Verify every URL in the metadata resolves, including Support and Marketing URLs and any link in
  the description.
- Walk every navigation path. Dead-end screens and buttons that do nothing read as unfinished.

**How a reviewer detects it.** They open the app and use it. This is the least subtle guideline on
the list and the one most often failed.

---

## 2.2 Beta and trial software

**What it says.** "Demos, betas, and trial versions of your app don't belong on the App Store — use
TestFlight instead." TestFlight builds are intended for public distribution and must comply with the
guidelines. **You cannot compensate testers**, including through crowd-sourced funding rewards.
Significant updates to a beta build should be submitted to TestFlight App Review before
distribution.

**What to do.** Strip "beta", "preview", "early access", and trial framing from the release build's
UI and metadata. Paid usability research needs a distribution route that is not TestFlight.

---

## 2.3 Accurate Metadata

**What it says.** Metadata — including privacy information, description, screenshots and previews —
must accurately reflect the core experience.

- **2.3.1** No hidden, dormant, or undocumented features. New features must be described **with
  specificity**; generic descriptions are rejected. Egregious or repeated misleading marketing leads
  to removal from the Developer Program.
- **2.3.3** Screenshots "should show the app in use, and not merely the title art, login page, or
  splash screen". Overlays and extended functionality may be included.
- **2.3.4** "App previews must use only video screen captures of the app itself." Sticker and
  iMessage extensions may show the Messages experience. Narration and text/image overlays may be
  added to explain unclear elements.
- **2.3.6** Answer the age-rating questionnaire honestly so the app aligns with parental controls.
- **2.3.7** App names limited to 30 characters; no trademark, competitor, pricing, or irrelevant
  keyword packing.
- **2.3.8** Icons, screenshots and previews must adhere to a **4+ age rating** even when the app is
  rated higher.
- **2.3.9** Display **fictional account information, never real personal data**.
- **2.3.10** No names, icons, or imagery of other mobile platforms.
- **2.3.12** "What's New" must describe the changes. Generic text is acceptable only for pure
  bug-fix, security, or performance releases.

**What to do.** Regenerate screenshots when the UI changes — a stale set is a misleading-metadata
finding, not a cosmetic one. Scrub "also available on Android" and any Play badge. Replace real user
names, avatars and emails in marketing assets with obvious fiction. Rewrite generic What's New on
any release that ships a feature.

---

## 3.1.1 In-App Purchase

**What it says.** Unlocking features or functionality — subscriptions, in-game currency, levels,
premium content, full-version unlocks — **must** use IAP. No license keys, AR markers, QR codes, or
cryptocurrencies as unlock mechanisms. Purchased currencies **cannot expire**. A restore mechanism
is required for restorable purchases. Loot boxes **must disclose odds** before purchase. Digital
gift cards or vouchers for digital goods must use IAP; physical gift cards mailed to the user may
use other payment. Non-subscription apps may offer a free time-based trial via a Price Tier 0
Non-Consumable named **"XX-day Trial"**.

**3.1.1(a)** StoreKit External Purchase Link Entitlements exist for linking out. The entitlement is
**not required for the US App Store** — US apps may include external purchase links without it.
Outside the US, without the entitlement, no external purchase buttons, links, or calls to action.

**What to do.**

- Audit every path that grants entitlement. Anything that unlocks digital value outside StoreKit is
  a **BLOCK**.
- Add a visible **Restore Purchases** control; its absence alone is a rejection.
- On the paywall, make the full renewal price the most prominent pricing element, show duration and
  any trial terms, and link Terms of Use and the privacy policy — 3.1.2 territory, checked at the
  same time.
- Put IAP test instructions in Review Notes: how to reach the purchase, what it unlocks, and where
  Restore lives.

---

## 4.2 Minimum Functionality

**What it says.** An app must provide features, content and UI that elevate it **beyond a repackaged
website**; it must be useful, unique, "app-like", and offer lasting entertainment value or adequate
utility.

- **4.2.2** Not primarily marketing material, advertisements, web clippings, content aggregators, or
  link collections.
- **4.2.3** Must work without requiring another app. **Disclose download size and prompt** before
  downloading additional resources on first launch.
- **4.2.6** Apps created from a template or an app-generation service are rejected unless submitted
  **directly by the content provider**.
- **4.2.7** Strict rules apply to remote desktop clients.

**What to do.** If the app is a webview shell, add capability the web cannot deliver: offline
storage, notifications, widgets, share extensions, Siri intents, hardware access. State the native
capabilities explicitly in Review Notes — a reviewer who sees a full-screen webview and no
explanation will reject. For an agency shipping many client apps, the client must submit from their
own account, or the work must consolidate into one app.

---

## 4.7 Mini apps, mini games, streaming games, chatbots, plug-ins, emulators

**What it says.** HTML5/JS mini apps and games, streaming games, chatbots and plug-ins are
permitted; **the developer is responsible for all software offered**. 4.7.1: follow §5.1 privacy,
provide objectionable-content filtering, content reporting with timely response, and user blocking;
follow §3.1 for digital goods. 4.7.2: **may not extend or expose native platform APIs** without
prior Apple permission. 4.7.3: **cannot share data or privacy permissions** with individual software
without explicit per-instance user consent. 4.7.4: must provide an **index of all software and
metadata** with universal links. 4.7.5: must let users identify software exceeding the app's age
rating, and use an age-restriction mechanism.

**What to do.** If the app embeds an LLM chatbot or runs third-party JS, this section applies even
when it does not feel like an app store. Build reporting, blocking, and filtering before submitting.

---

## 5.1.1 Data Collection and Storage

**What it says.** A privacy policy link is required in App Store Connect **and** inside the app,
identifying what is collected and how, all uses, confirmation that third-party recipients provide
equal protection, and an explanation of retention, deletion, and consent revocation. **Consent is
required even for anonymous collection.** Purpose strings must clearly and completely describe data
use. Data minimization applies. **Account deletion must be available in-app** where account creation
exists. Social credentials and tokens must not be stored off-device. Regulated industries — banking,
healthcare, gambling, legal cannabis, air travel, crypto exchanges — **must be submitted by the
legal entity providing the services**, not an individual developer.

**What to do.** Add the delete-account flow. Allow the app to be used without login where the
features are not account-based. Move the privacy policy link into Settings as well as App Store
Connect. If the app is in a regulated category and the account is an individual's, transfer it to
the company account **before** submitting — this cannot be fixed in an appeal.

---

## 5.1.2 Data Use and Sharing

**What it says.** No use, transmission, or sharing of personal data without permission. **Third-party
data sharing must be clearly disclosed, including sharing with third-party AI.** Explicit permission
is required before sharing. ATT is required for tracking. **No functionality may be gated on
enabling notifications, location, or tracking.** No repurposing data, no surreptitious profiling or
de-anonymizing. Contacts and Photos APIs may not be used to build a contact database. **No "Select
All" and no default-select-all for contacts.** HomeKit, HealthKit, Clinical Health Records,
MovementDisorder, ClassKit, and depth-and-facial-mapping data may **not** be used for marketing,
advertising, or use-based data mining.

**What to do.** Grep for a paywall or feature gate behind a permission prompt and remove it. If any
user content is sent to a third-party AI provider, disclose it in the privacy policy, in the App
Privacy answers, and in the UI at the point of sharing.

---

## Where the remaining risk lives

Sections not expanded here that still bite: **1.2** (user-generated content needs filtering,
reporting, blocking, and published contact info), **4.3** (spam and duplicate apps from one
developer), **4.8** (Sign in with Apple where a third-party SSO is offered), and **2.5.1** (private
API use). `rejections.md` maps each to a symptom and a fix.
