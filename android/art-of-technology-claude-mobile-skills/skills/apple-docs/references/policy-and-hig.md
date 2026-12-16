# Policy pages, guidelines, and the Human Interface Guidelines

Two different routes. Policy and help pages are ordinary server-rendered HTML. The HIG is not.

---

## 1. Policy and guideline pages — plain HTML, no JSON needed

All fetched 2026-08-06 `[verified]`. "Text" is visible characters after stripping scripts, styles and
tags.

| Page | URL | Status | Text |
| :--- | :--- | :--- | :--- |
| App Store Review Guidelines | `https://developer.apple.com/app-store/review/guidelines/` | 200 | **96,583** |
| Screenshot specifications | `https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/` | 200 | 33,160 |
| App privacy details | `https://developer.apple.com/app-store/app-privacy-details/` | 200 | 21,160 |
| Upcoming requirements | `https://developer.apple.com/news/upcoming-requirements/` | 200 | 9,821 |
| Third-party SDK requirements | `https://developer.apple.com/support/third-party-SDK-requirements/` | 200 | 6,133 |

The whole Review Guidelines document is on one page — all five sections (Safety, Performance,
Business, Design, Legal) and every numbered guideline. 96 KB of text is far too much to read into
context wholesale. Extract the guideline you need:

```bash
curl -s https://developer.apple.com/app-store/review/guidelines/ -o /tmp/asrg.html

# strip to text once, then work on the text
python3 - <<'EOF'
import re
h = open('/tmp/asrg.html', encoding='utf-8', errors='replace').read()
b = re.sub(r'<script.*?</script>', '', h, flags=re.S)
b = re.sub(r'<style.*?</style>', '', b, flags=re.S)
t = re.sub(r'[ \t]+', ' ', re.sub(r'<[^>]+>', ' ', b))
open('/tmp/asrg.txt', 'w').write(re.sub(r'\n\s*\n+', '\n\n', t))
EOF

grep -n -A6 '^ *5\.1\.1 ' /tmp/asrg.txt          # a specific guideline
grep -n -iE 'account deletion|sign in with apple' /tmp/asrg.txt
```

Which host groups render, in general `[verified]`:

| Path prefix | Renders on a plain fetch? |
| :--- | :--- |
| `/app-store/…` | Yes |
| `/help/app-store-connect/…` | Yes |
| `/support/…` | Yes |
| `/news/…` | Yes |
| `/videos/…` | Yes — see `wwdc-and-samples.md` |
| `/documentation/…` | **No** — JS shell |
| `/design/human-interface-guidelines/…` | **No** — JS shell |

`help.apple.com` is blocked at this environment's proxy — `curl: (56) CONNECT tunnel failed, response
403` `[verified as blocked here]`, the same failure earlier research on this repo hit. Use the
`developer.apple.com/help/app-store-connect/` equivalent, which does fetch.

The extraction above produced 98,363 bytes of text and both greps landed `[verified]`:

```
556: 5.1.1 Data Collection and Storage
558- (i) Privacy Policies: All apps must include a link to their privacy policy in the App Store
     Connect metadata field and within the app in an easily accessible manner. […]
567: (v) Account Sign-In: […] If your app supports account creation, you must also offer account
     deletion within the app. […]
```

Note `&nbsp;` survives the strip (`App&nbsp;Store&nbsp;Connect`). Substitute it out before matching a
phrase that spans a space.

---

## 2. The HIG — JSON route

The human-facing page is a JS shell (200, 17 KB HTML, **156 characters** of text) `[verified]`. Use:

```
https://developer.apple.com/tutorials/data/design/human-interface-guidelines/<page>.json
```

Verified `[verified]`:

| Path after `$BASE/` | Status | Size |
| :--- | :--- | :--- |
| `design/human-interface-guidelines.json` | 200 | 31,104 B |
| `design/human-interface-guidelines/app-icons.json` | 200 | 48,491 B |
| `design/human-interface-guidelines/foundations.json` | 200 | 32,750 B |
| `design/human-interface-guidelines/designing-for-ios.json` | 200 | 23,169 B |

A HIG page is `kind: "article"` with **no** `metadata.roleHeading` and **no** `metadata.platforms`
`[verified]`, and exactly one `primaryContentSections` entry of kind `content`. So the §6 discussion
recipe in `jq-recipes.md` reads the entire page body:

```bash
BASE=https://developer.apple.com/tutorials/data
curl -s "$BASE/design/human-interface-guidelines/app-icons.json" -o /tmp/hig.json

jq -r 'include "flat"; .references as $r
       | .primaryContentSections[] | select(.kind=="content") | .content[]
       | if   .type=="heading"     then "\n## " + .text
         elif .type=="aside"       then "> " + (.style | ascii_upcase) + ": " + (. | txt($r))
         else (. | txt($r)) end' -L /tmp /tmp/hig.json
```

Headings first, to target a subsection instead of pulling 48 KB:

```bash
jq -r '.primaryContentSections[] | select(.kind=="content") | .content[]
       | select(.type=="heading") | .text' /tmp/hig.json
```

On `app-icons.json` that lists `[verified]`:

```
Layer design · Icon shape · Design · Visual effects · Appearances
Platform considerations · tvOS · visionOS · watchOS · Specifications · Resources · Related
```

HIG pages are heavy on platform-conditional guidance and on tables of sizes. **Run the table recipe
(`jq-recipes.md` §6) before quoting prose** — the numbers are almost always in a table, and the naive
flattener destroys tables. On this page it is the whole answer `[verified]`:

```bash
jq -r 'include "flat"; .references as $r
       | .. | objects | select(.type=="table")
       | .rows[] | [ .[] | txt($r) ] | join(" | ")' -L /tmp /tmp/hig.json
```

```
Platform | Layout shape | Icon shape after system masking | Layout size | Style | Appearances
iOS, iPadOS, macOS | Square | Rounded rectangle (square) | 1024x1024 px | Layered | Default, dark, clear light, clear dark, tinted light, tinted dark
tvOS | Rectangle (landscape) | Rounded rectangle (rectangular) | 800x480 px | Layered (Parallax) | N/A
visionOS | Square | Circular | 1024x1024 px | Layered (3D) | N/A
watchOS | Square | Circular | 1088x1088 px | Layered | N/A
```

### There is no HIG index

```bash
$ curl -s "https://developer.apple.com/tutorials/data/index/human-interface-guidelines"
{"interfaceLanguages":{},"schemaVersion":{"major":0,"minor":1,"patch":0}}
```

200, 73 bytes, empty `[verified]`. Discover HIG pages by walking the topic tree from the root:

```bash
curl -s "$BASE/design/human-interface-guidelines.json" -o /tmp/higroot.json
jq -r '.references as $r | .topicSections[]? | .identifiers[]
       | ($r[.].title // .) + "  →  " + ($r[.].url // "?")' /tmp/higroot.json
```

```
Getting started  →  /design/human-interface-guidelines/getting-started
Foundations  →  /design/human-interface-guidelines/foundations
Patterns  →  /design/human-interface-guidelines/patterns
Components  →  /design/human-interface-guidelines/components
```

`[verified]` — note the root's single `topicSections` entry has an **empty** `title`. Recurse one more
level (fetch `foundations.json`, `components.json`, …) to reach individual pages.

---

## 3. Do not re-derive what the other skills already carry

Four `mobile-release` skills already hold these numbers with the source cited and a confidence mark
against each. Reaching for this skill to re-fetch them duplicates work and risks contradicting a
sourced table with an unsourced one.

Paths below are relative to this file.

| Question | Skill that owns it | File |
| :--- | :--- | :--- |
| Screenshot pixel dimensions and per-slot counts | `store-screenshots` | `../../store-screenshots/references/store-slots.md` |
| App preview duration, resolution, codec, poster frame | `store-preview-videos` | `../../store-preview-videos/references/apple-preview-specs.md` |
| Name / subtitle / keyword / promo-text limits, App Review Notes cap | `app-store-review` | `../../app-store-review/references/metadata-limits.md`, `../../app-store-review/references/review-notes.md` |
| Privacy manifest keys, required-reason API codes, ATT | `app-store-review` | `../../app-store-review/references/privacy.md` |
| Guideline numbers behind common rejections | `app-store-review` | `../../app-store-review/references/rejections.md`, `../../app-store-review/references/guidelines.md` |
| Which Apple URL is authoritative for each of the above | `app-store-review` | `../../app-store-review/references/refresh-sources.md` |
| App Store Connect API endpoints and the review-submission lifecycle | `app-store-publish` | `../../app-store-publish/references/review-submission-api.md` |
| TestFlight limits and Beta App Review | `app-store-publish` | `../../app-store-publish/references/testflight.md` |

Use this skill for those only to **refresh** a value one of them flagged as stale or `[unverified]`.
When you do, update that skill's file and its confidence mark —
`../../app-store-review/references/refresh-sources.md` §4 says how.
