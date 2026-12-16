# Metadata fields, limits, and the age rating

All specs read on **2026-08-05**. Confidence marks: `[verified]` = read off a primary Apple page on
that date. `[snippet]` = secondary source only. `[unverified]` = not confirmed anywhere.

---

## 1. Character limits

**Read the confidence column before quoting any number.** Apple publishes some of these and not
others, and the difference matters when a user asks "is that Apple's number?"

| Field | Limit | Localizable | Confidence and source |
|---|---|---|---|
| **App name** | **30 characters** (min 2) | Yes | `[verified]` — Apple's product-page reference ("up to 30 characters long") and guideline 2.3.7 ("App names must be limited to 30 characters") |
| **Subtitle** | **30 characters** | Yes | `[verified]` — product-page reference |
| **Promotional text** | **170 characters** | Yes | `[verified]` — product-page reference. Editable **without** a new build or submission |
| **Keywords** | **100 characters total**, comma-separated, **no spaces after commas** | Yes | `[verified]` — product-page reference, verbatim |
| **App Review Notes** | **up to 4000 bytes** — bytes, not characters | No | `[verified]` — App Review Information reference |
| Description | 4,000 characters | Yes | **`[snippet]`** — Apple's pages do not state it. Multiple third parties agree; it matches long-standing App Store Connect behaviour; no Apple page says it |
| What's New (release notes) | 4,000 characters | Yes | **`[snippet]`** — same caveat |

Apple's "Required, localizable, and editable properties" reference **publishes no character limits
at all** `[verified]` — it lists required/localizable/editable flags only. Anyone citing Apple for
the 4,000-character description is citing a third party.

The bytes-vs-characters distinction on App Review Notes is real: multi-byte characters (accents,
emoji, CJK) each consume more than one byte, so a note that looks well under 4,000 can be rejected.

---

## 2. Required, localizable, editable

`[verified: https://developer.apple.com/help/app-store-connect/reference/required-localizable-and-editable-properties/]`

| Field | Required | Editable after creation |
|---|---|---|
| App Name | Yes, localizable | **No** |
| Bundle ID, SKU, Primary Language, Version Number | Yes | **No** |
| Primary Category | Yes | Yes (Secondary Category optional) |
| **Privacy Policy URL** | **Yes** for iOS and macOS | Yes |
| Age Rating | Yes | Yes |
| Data Types (App Privacy) | Yes | Yes |
| What's New | **Required for version updates only**, localizable | Yes |
| Support URL | Not marked required on that page, but required in practice | Yes |
| Marketing URL, Copyright, Privacy Choices URL | Optional | Yes |

tvOS is the exception on privacy policy: it requires the policy **text** in the Apple TV Privacy
Policy field, not a URL `[verified]`.

Because the app **name is not editable after creation**, get it right the first time. A rename means
a new app record.

---

## 3. Age rating

`[verified: https://developer.apple.com/help/app-store-connect/reference/age-ratings/]`

Tiers: **4+, 9+, 13+, 16+, 18+**, plus **Unrated**. Unrated cannot be published on the App Store,
though it may be permitted on alternative marketplaces. Note the modern tiers — the older scheme was
4+/9+/12+/17+, and any checklist still using 12+/17+ is out of date.

Question categories:

- **In-App Controls** — Parental Controls, Age Assurance
- **Capabilities** — Unrestricted Web Access, User-Generated Content, Social Media, Social Media
  Disabled for Users Under 13, Messaging and Chat, Advertising
- **Mature Themes** — Profanity or Crude Humor, Horror/Fear Themes, Alcohol/Tobacco/Drug Use or
  References
- **Medical or Wellness**
- **Sexuality or Nudity**
- **Violence** — Cartoon or Fantasy, Realistic, Prolonged Graphic or Sadistic Realistic, Guns or
  Other Weapons
- **Chance-Based Activities** — Gambling, Simulated Gambling, Contests, Loot Boxes

Ratings can differ by OS version: a distinct set of values applies to devices on iOS 26 / iPadOS 26 /
macOS Tahoe 26 / tvOS 26 / visionOS 26 / watchOS 26 and later `[verified]`.

Two guidelines attach to this `[verified]`:

- **2.3.6** — answer the questionnaire **honestly** so the app aligns with parental controls.
- **2.3.8** — **icons, screenshots and previews must adhere to a 4+ age rating** even when the app
  itself is rated higher. A mature app with mature marketing assets is a rejection.

An AI or chatbot feature usually changes the correct answers here. Re-run the questionnaire when one
is added; a rating that no longer matches the content is a 2.3.6 finding.

---

## 4. Writing the fields

Not rules, but the shapes that survive review:

- **Name / subtitle.** 2.3.7 forbids packing in trademarks, competitor names, prices, or irrelevant
  keywords `[verified]`. The subtitle is not a second keyword field.
- **Keywords.** 100 characters is the whole budget including commas. No spaces after commas — a
  space costs a character. Do not repeat words already in the name; they are already indexed
  `[unverified]`.
- **Description.** 2.3.1 requires new features to be described **with specificity**; generic
  descriptions are rejected `[verified]`. Do not describe features that are not in this build, and
  do not mention other mobile platforms (2.3.10) `[verified]`.
- **What's New.** Required for updates `[verified]`. Generic text is acceptable **only** for a pure
  bug-fix / security / performance release (2.3.12) `[verified]`.
- **Promotional text.** The only field editable without a submission — use it for anything
  time-sensitive so a campaign never requires a new binary.
- **Subscription apps** must carry Terms of Use (EULA) and privacy policy links plus auto-renewal
  terms in the description or the EULA field, in addition to the in-app disclosures `[verified: 3.1.2]`.

If ASO copywriting rather than compliance is the task, the third-party `app-store-aso` skill covers
it; this skill only decides whether the copy will pass review.
