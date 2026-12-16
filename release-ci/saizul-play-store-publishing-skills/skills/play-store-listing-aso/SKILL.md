---
name: play-store-listing-aso
description: Write and check a Google Play store listing and its App Store Optimization (ASO) copy in English and Bangla - app title (30 characters), short description (80), full description (4000), keyword research and placement, screenshot captions, feature graphic text and what's-new notes - with a script that lints the listing for length limits, promotional or ranking words banned by the metadata policy (best, number one, free, sale, সেরা, ফ্রি), emoji and repeated symbols, ALL CAPS, testimonials and download claims, keyword stuffing, placeholders, and target-keyword coverage. Use when the user asks to write, improve, translate or review a Play Store listing, app description, app title, short description, ASO keywords, or screenshot text, or after a metadata policy rejection. Not affiliated with Google.
license: MIT
compatibility: Python 3.10+ standard library only. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play store listing and ASO

The listing has two readers: people deciding in three seconds, and Play's search and policy
review. Good listings lead with the user's problem, use the words people actually search for,
and avoid the claims the metadata policy rejects.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Write the Play Store description for my app", "improve my short description"
- "Which keywords should be in the title?", "translate the listing to Bangla"
- "My app was rejected for metadata" or "misleading claims"
- Screenshot captions, feature graphic headline, release notes

## When not to use

- Data safety answers: `play-data-safety`
- Appeals after a rejection is already issued: `play-policy-appeal` (come back here to fix the text)

## Workflow

1. **Gather facts.** App name, the one problem it solves, the audience, three to five core
   features, what makes it different, languages and countries, competitor app names. Never
   invent features, awards, user numbers or ratings.
2. **Keyword list.** Brainstorm 15-30 phrases users would type (English, Bangla script and
   common Banglish spellings for Bangladesh). Check them with Play search autocomplete and
   competitor titles. Pick one primary keyword for the title and three to five secondary ones.
   See [references/aso-guide.md](references/aso-guide.md).
3. **Draft** using the structure in the guide:
   - Title (30): brand plus one descriptor with the primary keyword, for example
     `MyTaka: Expense Tracker`.
   - Short description (80): the benefit in plain words, one secondary keyword.
   - Full description (4000): opening two lines that work above the fold, feature list with short
     bullets, who it is for, privacy and offline notes, support contact.
   - Write the Bangla listing as a real localisation, not a word-for-word translation.
4. **Lint it.** Save as JSON or Markdown with `Title`, `Short description` and `Full description`
   headings, then run:
   ```bash
   python3 scripts/listing_lint.py listing.md --keywords "expense tracker,budget,হিসাব" --brand MyTaka
   python3 scripts/listing_lint.py listing-bn.json --json
   ```
   Fix every error and warning, or explain to the user why a warning is a false positive (for
   example "Top Up" in a mobile recharge app, which you can add to `--brand`).
5. **Graphics text.** Two to five screenshot captions (four to six words each, benefit first),
   feature graphic headline, and confirm screenshots show the real app UI.
6. **Deliver** the final copy per language with character counts, the keyword map, and a note
   to re-check rankings after two to four weeks and iterate one element at a time (Play Console
   store listing experiments can A/B test it).

## Output

```text
Title (23/30): MyTaka: Expense Tracker
Short (74/80): Track daily income and expenses in Bangla or English. Works offline too.
Full description: 1,840/4000 characters, lint clean
Keywords: expense tracker (title), budget (short), হিসাব খাতা (full x2), daily expense (full)
Screenshot captions: "Add an expense in 2 taps" | "See where your money goes" | ...
```
