# Decisions that are cheap now and expensive later

Research date 2026-08-06. Confidence marks are as declared in `../SKILL.md`.

These come up during feature work (phase 5), but each one should be **raised in phase 1 or 2**, while
it is still a sentence in a conversation rather than a migration. For each: the question to ask, the
cheap version of the decision, and what it turns into if nobody asks.

Every one of them is also something `app-store-review` or `play-store-listing` will find later. The
difference is whether you find it in week one or in the week you wanted to launch.

---

## 1. Permissions

**Ask:** which permissions will this app request, and is each one required by a **core** feature?

**Cheap now:** request nothing until a feature needs it, and prefer the narrower API every time.
`play-store-listing` names the narrower alternative for each restricted permission — the photo picker
instead of `READ_MEDIA_*`, `<queries>` elements instead of `QUERY_ALL_PACKAGES`, the Storage Access
Framework or MediaStore instead of `MANAGE_EXTERNAL_STORAGE`, user-granted `SCHEDULE_EXACT_ALARM` gated
on `alarmManager.canScheduleExactAlarms()` instead of `USE_EXACT_ALARM` `[verified]`.

**Expensive later:**

- Play **restricted-permission declaration forms**, some requiring a demo video, reviewed in weeks and
  sometimes denied `[verified]`
- `ACCESS_BACKGROUND_LOCATION` is only permitted where background location is a **core feature**
  `[verified]` — if it turns out not to be, the feature is cut, not the permission
- SMS / Call Log require registered default-handler status, and **default-handler status must be
  requested before the permissions** `[verified]`
- On iOS, a framework touched without its purpose string in `Info.plist` **crashes on first use**
  `[verified]` for ATT, `[unverified]` as a general rule — and it is a straight guideline rejection
- Unused permissions still in the manifest are a free rejection `[verified]`

**Cheapest possible action today:** delete every permission the template added that you cannot justify
in one sentence.

---

## 2. Data you collect

**Ask:** what personal data will leave the device, who receives it, and why?

**Cheap now:** decide the answer before the code exists, and keep a running table of
*field → purpose → recipient → retention*. That table **is** the Play Data safety form and the App
Privacy answers; maintaining it during development costs nothing and reconstructing it afterwards is
archaeology.

**Expensive later:**

- **A Data safety answer that contradicts actual SDK behaviour is one of the most common Play rejection
  causes** `[verified]`
- App Privacy answers plus `PrivacyInfo.xcprivacy` with correct **required-reason API codes** and
  third-party SDK signatures `[verified]`
- a privacy policy that has to say something specific and true, at a stable public URL, before
  submission `[verified]`
- possibly a data-deletion path, and on iOS **in-app account deletion is mandatory if account creation
  exists** (5.1.1(v)) `[verified]`
- ATT prompt and `NSUserTrackingUsageDescription` if anything counts as tracking `[verified]`
- `AD_ID` declared in the manifest for API 33+ **and** in the Data safety form if any SDK reads the
  advertising id `[verified]`

**Cheapest possible action today:** write down whether the app will collect anything at all. "No" is a
valid and extremely cheap answer, and it stays valid only if someone is guarding it.

---

## 3. Third-party SDKs

**Ask:** for each SDK, what does it collect, does it appear on Apple's third-party SDK list, and does
it ship a privacy manifest and a signature?

**Cheap now:** audit an SDK **before** adding it. Apple's third-party SDK list requires a privacy
manifest and a signature for named SDKs `[verified]` — an SDK version that predates that requirement
will upload fine and then hold a version submission `[verified: seen as a validation warning]`.

**Expensive later:**

- a held submission, resolved by bumping an SDK version, which is a dependency upgrade under deadline
- Data safety and App Privacy answers that must be corrected to match the SDK
- an analytics or ads SDK can single-handedly move the app into a stricter policy band — ads
  declaration, target-audience rules, Designed for Families constraints if any under-13 band is
  selected `[verified]`
- removing an SDK late means removing whatever product feature depended on it

**Cheapest possible action today:** keep the shell's dependency list empty, and make adding an SDK a
decision with a named owner rather than a convenience.

---

## 4. In-app purchase versus external payment

**Ask:** does the app sell anything, is what it sells **digital**, and where does the transaction happen?

**Cheap now:** decide before the paywall is designed. The store rules constrain the UI, the server, and
the entitlement model, not just the payment call.

**Expensive later:** the paywall, the receipt/entitlement backend, and the highest-risk rejection
surface on either store, all rebuilt at once.

**Confidence:** the specific rules are `[unverified]` here **on purpose**. Digital-goods policy, the
narrow external-payment entitlements, and the regional variations have changed more than once a year on
both stores. Resolve them at the moment you need them:

- iOS: the App Store Review Guidelines pages fetch as **plain HTML** — use `apple-docs` to read the
  current 3.1.x wording rather than recalling it
- Android: `android docs search` via `android-cli`, plus the current Play payments policy

Do not let an agent answer an IAP-policy question from memory. That is the single most likely place in
this whole plugin for a confidently wrong answer to cost a rebuild.

---

## 5. Minimum OS version

**Ask:** what is the lowest OS you will support, and what is the evidence?

**Cheap now:** pick a floor from actual target-market data, write down the reason, and revisit it once
a year on a schedule rather than under pressure.

**Expensive later:**

- **raising** the floor drops installed users, who simply stop receiving updates
- **lowering** it multiplies the device matrix, the test bill, and the number of platform APIs you must
  guard with availability checks

Keep this separate from Play's **target** API floor, which is not a choice: from **2026-08-31**, new
apps and updates must target API **36** for phone/tablet, 35 for Wear OS and Automotive, 34 for TV and
XR, with a per-app extension to 2026-11-01 available through a form in Play Console `[verified]`.
Existing published apps not being updated must target API 35 or higher to stay available to new users
on newer devices `[verified]`. Set `targetSdk = 36` and `compileSdk = 36` for a phone/tablet app
shipping now `[verified]`.

**Cheapest possible action today:** set both floors in the shell, in phase 3, so the first real build
already satisfies the store.

---

## 6. Account creation and login walls

**Ask:** will the app have accounts, and can a reviewer see the product without one?

**Cheap now:** if there are accounts, create the **non-expiring reviewer demo account** in phase 3,
against the shell, and keep it working forever after. Put it in App Store Connect → App Review
Information → Sign-in required, and in the Play pre-launch report settings.

**Expensive later:**

- **no demo account is a straight rejection** on iOS, and Apple requires one that **must not expire**
  `[verified]`
- the Play **pre-launch report** crawler stalls at a login wall without credentials, making the report
  worthless — and it is the cheapest crash-and-accessibility signal you get `[snippet]`
- account creation on iOS obliges **in-app account deletion** (5.1.1(v)) `[verified]`
- third-party or social sign-in brings its own guideline surface, and Sign in with Apple obligations
  `[unverified]`

**Cheapest possible action today:** if accounts are in scope, add "reviewer account that never expires"
to the backlog now and make it someone's job.

---

## 7. Device families and form factors

**Ask:** iPhone only, or iPhone and iPad? Phone only, or tablets, Wear, TV, Auto?

**Cheap now:** set `TARGETED_DEVICE_FAMILY` honestly in phase 3. The Xcode template default `1,2`
declares iPad, which makes 13" iPad screenshots mandatory and puts an iPhone-width layout in front of a
reviewer on an iPad `[verified]`.

**Expensive later:** a whole extra screenshot set per localization, an iPad layout pass, and a
layout-quality rejection. On Android, a `resizeableActivity` app surfaced to large-screen users with
only phone screenshots looks broken rather than adaptive `[verified]`.

**Cheapest possible action today:** one build-setting edit.

---

## The phase 1 conversation, in seven questions

Ask these together. Each answer removes a class of late surprise.

1. Which permissions, and is each one core?
2. What personal data leaves the device, and to whom?
3. Which third-party SDKs, and have they been audited?
4. Does the app sell anything digital?
5. What is the minimum OS, and why that number?
6. Are there accounts, and who owns the reviewer demo account?
7. iPhone-only or iPad too; phone-only or tablets too?

Record the answers in the repo. When one changes — and one will — the change is visible, and the
declaration work it triggers is scheduled rather than discovered.
