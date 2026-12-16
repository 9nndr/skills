# Google Play launch checklist

Policies change several times a year. Treat the items below as the list of things to check, and confirm the current
rule in Play Console and the Play Help Center before relying on any detail. Mark anything you could not confirm as
unverified when reporting to the user. For the rules behind this list and their dates (target API, developer
verification, user data, children, privacy law) see `policy-and-compliance.md`.

## Account

- **Personal vs organization account.** Some categories (health apps among them, per Play's developer account
  requirements at the time of writing) are expected to come from organization accounts, which need a D-U-N-S number.
  Whether a general habit/wellness tracker without medical claims falls under this was unclear; ask Play support
  before creating the app listing. Never hide features in declarations to get around it.
- **New personal accounts** must run a **closed test with at least 12 testers for 14 continuous days** before they
  can publish to production (Play Help Center at the time of writing). Plan this into the schedule; it is the longest
  item on the list.
- Identity verification, phone verification and device verification happen in Play Console.
- **Trader status** (EU Digital Services Act): declaring yourself a trader shows your legal name, address, phone and
  email on the store page. Use a business address, not a home address, if you sell. Trader status is not a free
  choice: if you are registered as a business or sell for money, you are one. A trader's phone number may need to be
  public, with a deadline set by Play; put the date in the project notes.

## App setup

- Package name is final.
- Target API level meets the current requirement.
- App bundle (`.aab`) signed with the upload key; Play App Signing on. Keep the upload keystore and its password
  outside the repository and **back both up in two places before the first upload**. Play can reset a lost upload
  key through support, but it takes days and blocks every update meanwhile.
- After the first upload: app signing key fingerprints into Firebase and `assetlinks.json` (`release-build-and-r8.md`).
  With Google sign-in on Credential Manager and no Firebase, add a third Android OAuth client (package + app signing
  SHA-1) in Google Cloud. The key only exists after the first upload, so upload to internal testing first, add it,
  and sign in from a Play install before going to production. A sideloaded build signed with the upload key works
  and hides the problem.
- In-app products and subscriptions created, base plans and offers active, license testers added.

## Declarations in Play Console

- **Privacy policy URL**: a public page, in the languages you support, that matches what the app really does. List
  every cloud service that receives data (auth, database, push, backend, AI provider), what is sent, why, how long it
  is kept, and how to delete it. Update it whenever a new kind of data leaves the device.
- **Data safety form**: what is collected (email, name, user id, health and fitness data, user content, device
  tokens), whether it is optional, shared or only processed by service providers, encrypted in transit, deletable.
  Keep your answers in the repo so they can be updated with the code.
- **Account deletion**: in the app **and** at a public web URL that explains how to request deletion and what is
  deleted. Required when the app lets users create accounts.
- **Health apps declaration**, content rating questionnaire, target audience (e.g. 13+), ads declaration ("no ads" if
  true).
- **Permissions declarations**: exact alarms need a justification; `USE_EXACT_ALARM` is only for alarm and calendar
  apps; background location, SMS and call log have their own forms.
- **AI-generated content**: an in-app way to report offensive or harmful output without leaving the app.

## Store listing

- First screenshot carries the download decision: one big, plain promise and a real screen. Say what the app is and
  what the user gets; avoid words nobody says out loud ("effortlessly").
- If the app tracks health or wellness data without being a medical device, say so in the description ("not a
  medical device; does not diagnose or treat") and in the app's About screen.
- Subscription wording in the listing must match the app.
- **Screenshot size**: phone and tablet screenshots must be 16:9 or 9:16 (each side 320 to 3,840 px, long side at
  most twice the short one). A 1:2 frame, which many modern phones capture, is rejected. Crop or pad before upload.
  Foldable screenshots are optional.
- **AI-made assets**: when saving the listing, Play asks whether any asset (icon, feature graphic, screenshots) was
  created or edited with AI, and has you tick each one. Answer truthfully; art from an image generator counts.
- The listing is only a **draft** until the whole app is sent for review: the page looks empty (no icon, no
  screenshots, name "package (unreviewed)") even for testers installing from Play. This is expected, not a bug.

## Testing tracks and the first review

- The **internal test** list is an e-mail list created in Play Console. Lists belong to the developer account and
  can be reused by internal and closed tracks; adding an address to the list changes every track that uses it.
  Testers open the track's opt-in link with the same Google account that is on the list.
- A **closed test** release cannot be saved until the default store listing has been saved to the end (full
  description present, AI-asset question answered). Create it from the library bundle you already uploaded; pick
  countries and a tester list. Nothing leaves the account until you press "send for review" on the Publishing
  overview page; the dialog "go to publishing overview?" after each save can be dismissed.
- Sending changes for review is **one batch** (listing, declarations, track). Play runs quick automatic checks
  first (up to about 14 minutes), then the review (Play says up to 7 days). Ask the owner before sending.
- The 12-tester rule counts testers who are opted in at the same time for 14 days in a row, not 14 days per person.
  Collect 15 to 20 addresses (Android phone, Google account) because some people never join or leave. Do not buy
  testers; testers who never open the app can make the production application fail.
- Install once from the Play opt-in link with a real account to check Google sign-in against the app signing key
  (see App setup above).

## In the app before release

- About screen: version, privacy policy link, terms (if you have them), open-source licenses (fonts, animations,
  libraries; generate the list from the dependency report).
- Subscription screen: price, period and auto-renewal visible before purchase; manage/cancel link
  (`billing-and-subscriptions.md`).
- Consent screens for sensitive processing (health data to a cloud AI): separate "I have read" (information) from
  "I consent" (explicit consent) where your privacy law requires it; store time and text version.
- No debug-only switches reachable in release.
- R8 release build walked on an emulator and on a real phone (`release-build-and-r8.md`).

## Legal review

Privacy law, consumer law (auto-renewal disclosure, "was" prices, withdrawal rights), hosting liability for user
content and tax registration are country-specific. Prepare a list of concrete questions for a lawyer and an
accountant instead of guessing; note in the project which answers are still open.

## After launch

- Watch Android vitals (crash and ANR rates) and the pre-launch report.
- Real-time developer notifications for subscriptions if the server needs to know about renewals and refunds.
- Keep a changelog per `versionCode`.
