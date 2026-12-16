# Policy and compliance: Google Play rules and the law

`play-store-launch.md` is the checklist for one release. This file is about staying allowed on Play over time:
which rules exist, when they change, and what to build into the app so a review does not stop it. Dates below were
checked in December 2026. Play changes policies several times a year, so confirm each one on the pages listed
under "Where the current rule lives" before relying on it, and tell the user which items you could not confirm.

This is not legal advice. Where the answer depends on a country's law, write the concrete question down for a
lawyer or an accountant instead of guessing.

## Where the current rule lives

| What | Where |
| --- | --- |
| Every policy with its effective date | Play Console Help: "Policy deadlines" and "Updated policies" |
| Upcoming changes | The Policy Center in Play Console, and the monthly Play newsletter on developer.android.com |
| Target API level | developer.android.com/google/play/requirements/target-sdk |
| Developer verification | developer.android.com/developer-verification |
| Your app's issues | Play Console > Policy status, and the email address on the developer account |

Read the Policy status page before every release. A warning there has a deadline; missing it removes the app or
blocks updates.

## Requirements with dates (as of December 2026)

- **Target API level.** From 31 August 2026, new apps and updates must target Android 16 (API 36); existing apps
  must target at least Android 15 (API 35) to stay visible to new users on newer devices (an extension to
  1 November 2026 could be requested). The rule moves up one level every year around August, so plan the bump
  in spring. The starter targets 37.
- **Developer verification.** Apps on certified Android devices must come from a registered developer. Enforcement
  began on 30 September 2026 in Brazil, Indonesia, Singapore and Thailand and is planned to go global in 2027.
  Play developers register in Play Console. Limited distribution accounts let students and hobbyists share with a
  small number of devices without ID or fee. Check whether the user's account is registered before launch.
- **Closed test for new personal accounts.** Personal accounts created after 13 November 2023 need a closed test
  with at least 12 testers opted in for 14 days in a row, still enrolled when production access is requested.
  Internal and open testing do not count, and access is not granted automatically after 14 days.
- **Coming in 2027** (announced, check before acting): from 27 January 2027 a Contacts permissions policy, geofencing
  removed as a foreground service use, and no `READ_CALL_LOG` for phone-call account verification (use the SMS
  Retriever or Digital Credentials API). From 25 August 2027 the local network permission only for core features
  where device pickers are not enough.

## Rules that shape the code

Build these in from the start; adding them after a rejection costs a release cycle.

### Personal and sensitive data

- **Prominent disclosure** inside the app, before the permission prompt, whenever the user would not expect the
  data use (background location, contacts, accessibility services, data sent off the device). It says what is
  collected, why and how it is used, in the app's own screen, not only in the privacy policy.
- **Consent** is an explicit action (a button like "Agree"). Back, home, tapping outside or a screen that closes by
  itself is not consent. Record the time and the text version when the law requires proof.
- The disclosure does not replace the privacy policy or the Data safety form; all three must agree with each other
  and with what the code does. Keep the Data safety answers in the repo next to the code.
- Ask for each permission when its feature is used, not at first launch (`permissions.md`). Fewer permissions mean
  fewer declaration forms and fewer rejections.

### Children and families

- If children are in the target audience (even partly), the Families policy applies: only Families self-certified
  ad SDKs, no personalized ads or remarketing for children, and no SDKs not approved for child-directed services.
- An app for all ages that may attract children needs a neutral age screen (ask the age without hinting at the
  "right" answer) and must treat children's sessions as child-directed.
- Anonymous or random chat apps may not target children (from 26 August 2026).
- Children's data has its own laws (COPPA in the US, GDPR's age of consent in the EU, local rules elsewhere):
  collect as little as possible and note the open questions for a lawyer.

### Content created by users or by AI

- User content needs reporting, blocking and moderation. AI-generated content needs an in-app way to report
  offensive output without leaving the app (`play-store-launch.md`).
- AppFunctions (actions an app exposes to AI agents) must not deceive or manipulate agents, bypass security, or
  interfere with other apps (policy announced October 2026).

### Money

- Digital goods and features sold in the app go through Play Billing (`billing-and-subscriptions.md`); physical
  goods and services use other payment methods. Some countries allow alternative billing under separate programs:
  check the current program before offering it.
- Subscription screens show price, period, renewal and how to cancel before purchase.
- Health, finance, loans, gambling, news and VPN apps have extra declarations or account types: look them up for
  the app's category before building.

### Accessibility

- The EU Accessibility Act applies since 28 June 2025 to consumer services such as e-commerce, banking and
  transport, including their apps. Very small businesses may be partly exempt, but the scope differs by country:
  design accessibly from the start instead of relying on the exemption.
- In practice: content descriptions, 48 dp touch targets, contrast, text that scales to 200%, TalkBack order and
  actions (`compose-ui.md`). The same work helps every user and the store rating.

## Privacy law by where the users are

The app follows the law of where its users live, not only where the developer lives. For each launch country,
answer these and keep the answers in the project:

1. What personal data is processed, on what legal basis (consent, contract, legitimate interest)?
2. Is any of it sensitive (health, biometrics, location history, children's data)? Sensitive data usually needs
   explicit consent and a higher bar of security.
3. Does data leave the country (cloud servers, AI providers)? Some laws need consent or a contract for transfers.
4. How does a user see, export and delete their data, and how fast must you answer?
5. Does the developer need to register with a data protection authority? (For example, Turkey's KVKK has a
   registry, VERBIS, with its own thresholds; the EU GDPR requires a representative in the EU for some non-EU
   developers.) Ask a lawyer; do not guess the thresholds.
6. What does the privacy policy need to say in that language?
7. Does the law require a separate privacy notice shown at or before sign-up (not only a policy page)? An app with
   optional accounts and servers abroad usually needs one: who collects, what, why, the legal basis, where it is
   sent, how long it is kept, and the user's rights. Put it on the web page and link it from the account screen.
   If the policy exists in two languages, give each language its own URL and link the one that matches the store
   listing's language.

The less data the app collects, the shorter every one of these answers. "Stored only on the phone, nothing sent"
is the easiest position to defend; design for it when the features allow.

## When Play rejects or warns

1. Read the email and Policy status page in full; it names the policy and often the exact screen or permission.
2. Fix the cause in the code or the declaration, not the wording. Never hide a feature from reviewers.
3. Reply through the appeal form with what changed. Keep a log of rejections and fixes in the repo; the same
   policy tends to come back.
