# Refreshing this skill from Apple

Everything in this skill was read on **2026-08-05**. Apple changes screenshot sizes, adds
required-reason codes, and renumbers guidelines without announcement. This page is how to re-derive
each fact instead of trusting a cached table.

---

## 1. Which Apple hosts render, and which do not

| URL shape | Fetchable directly? | How to read it |
|---|---|---|
| `developer.apple.com/app-store/review/guidelines/` | **Yes** — server-rendered | Plain fetch |
| `developer.apple.com/help/app-store-connect/…` | **Yes** — server-rendered | Plain fetch |
| `developer.apple.com/support/…` | **Yes** | Plain fetch |
| `developer.apple.com/documentation/…` | **No** — a single-page app; a plain fetch returns only a `<title>` | `developer.apple.com/tutorials/data/documentation/<path>.json` |
| `developer.apple.com/design/human-interface-guidelines/…` | **No** — same | `developer.apple.com/tutorials/data/design/human-interface-guidelines/<page>.json` |
| `help.apple.com/…` | Was unreachable at the proxy during research | Use the `/help/app-store-connect/` equivalent |
| `docs.fastlane.tools` | Was unreachable at the proxy during research | `raw.githubusercontent.com/fastlane/fastlane` and `/fastlane/docs` at `master` |

The JSON path is the same slug as the human-facing URL, lowercased, with `.json` appended. A 404
means the slug is wrong, not necessarily that the page is gone — open the parent page's JSON and
read its topic list rather than guessing sibling slugs.

---

## 2. Source of record, per fact

| Fact in this skill | Authoritative URL |
|---|---|
| Screenshot display sizes, counts, formats, alpha rule | `https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/` |
| App preview duration, resolution, codec, audio | `https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications/` |
| App Review Information fields and the 4000-byte Notes cap | `https://developer.apple.com/help/app-store-connect/reference/app-review-information/` |
| Which metadata fields are required / localizable / editable | `https://developer.apple.com/help/app-store-connect/reference/required-localizable-and-editable-properties/` |
| Name / subtitle / promo text / keyword limits | `https://developer.apple.com/app-store/product-page/` |
| Age-rating tiers and question categories | `https://developer.apple.com/help/app-store-connect/reference/age-ratings/` |
| Every guideline quoted in `guidelines.md` | `https://developer.apple.com/app-store/review/guidelines/` |
| App Privacy buckets, data categories, tracking definition | `https://developer.apple.com/app-store/app-privacy-details/` |
| Privacy manifest keys | `…/tutorials/data/documentation/bundleresources/app-privacy-configuration.json` |
| Required-reason categories and reason codes | `…/nsprivacyaccessedapitypes/nsprivacyaccessedapitype.json` and `…/nsprivacyaccessedapitypereasons.json` under the same path |
| The May 1, 2024 enforcement statement | `https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api` (via the JSON form) |
| Third-party SDK list requiring manifest + signature | `https://developer.apple.com/support/third-party-SDK-requirements/` |
| `NSUserTrackingUsageDescription` behaviour and copy rules | `…/documentation/bundleresources/information-property-list/nsusertrackingusagedescription.json` |
| App icon size and layering rules | `…/design/human-interface-guidelines/app-icons.json` |
| TestFlight limits (in `app-store-publish`) | `https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/` |
| Upcoming enforcement deadlines | `https://developer.apple.com/news/upcoming-requirements/` |

---

## 3. Refresh commands

```bash
BASE=https://developer.apple.com/tutorials/data

# Privacy manifest keys, then the required-reason categories and codes
curl -s $BASE/documentation/bundleresources/app-privacy-configuration.json | python3 -m json.tool
curl -s $BASE/documentation/bundleresources/app-privacy-configuration/nsprivacyaccessedapitypes/nsprivacyaccessedapitype.json | python3 -m json.tool
curl -s $BASE/documentation/bundleresources/app-privacy-configuration/nsprivacyaccessedapitypes/nsprivacyaccessedapitypereasons.json | python3 -m json.tool

# ATT purpose string, app icon rules
curl -s $BASE/documentation/bundleresources/information-property-list/nsusertrackingusagedescription.json | python3 -m json.tool
curl -s $BASE/design/human-interface-guidelines/app-icons.json | python3 -m json.tool

# Server-rendered pages — plain fetch is enough
curl -s https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/ -o screenshots.html
curl -s https://developer.apple.com/app-store/review/guidelines/ -o guidelines.html
```

---

## 4. What to do with a discrepancy

1. **Trust the page over this skill.** These files are a dated snapshot, nothing more.
2. Update the row **and** its confidence mark. A number re-read from Apple today becomes
   `[verified]`; a number you could not find becomes `[snippet]` or `[unverified]`, not a silent
   deletion.
3. Update `last_verified` in the SKILL.md frontmatter and the date stamps in section 2 of the skill
   and in `metadata-limits.md`.
4. Note what changed. "6.7" was removed from Apple's list" is more useful to the next reader than a
   table that quietly no longer mentions it.

---

## 5. Two known landmines

- **The 6.7" screenshot size does not exist in Apple's current list.** Plenty of third-party
  checklists, blog posts, and older tooling still demand it. If a tool asks for 6.7", the tool is
  stale — the iPhone requirement is 6.9", with 6.5" accepted only when 6.9" is absent.
- **The 4,000-character description limit is not an Apple-published number.** Only App Review
  Notes has a published cap, and it is **4000 bytes**. Do not attribute the description figure to
  Apple.
