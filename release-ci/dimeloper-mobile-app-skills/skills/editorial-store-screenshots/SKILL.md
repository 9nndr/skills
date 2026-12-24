---
name: editorial-store-screenshots
description: Rework a plain App Store or Google Play screenshot set (flat background, small centred caption, one straight phone per panel) into an editorial strip - alternating colour panels, large two-voice headlines, tilted and shared phones, UI cards lifted out of the device, every panel filled. Use when asked to redesign store screenshots, make a listing more appealing or "pop", build a panoramic or connected screenshot set, or produce a variant for a Product Page Optimization or Play listing experiment. Produces a brief, a rendered strip and per-panel PNGs. It does not capture the app (store-capture), scaffold the editor (app-store-screenshots) or write listing text (aso).
---

# Editorial store screenshots

The plain set describes screens. The editorial set makes one claim per panel and
uses the screen as evidence. Everything below follows from that.

Starting point: `template/` next to this file (`deck.html`, `deck-data.js`,
`render.sh`, `seams.sh` and placeholder captures). Copy it into the app's
assets repo and keep its stage, phone and crop CSS instead of starting over.
The placeholders only mark where real captures go; replace every one before
anything ships.

## 0. Before designing

1. Read the product's own rules first: its screenshot guide, listing copy and
   AGENTS.md. Product rules on claims (no prices, no ratings, no medical claims,
   platform-only features) beat this skill.
2. Find the real captures. Real UI only: every phone and every lifted card is a
   crop of an actual capture. If a claim has no capture, list it as "needs
   capture" and hand it to whatever captures the app (`store-capture` if
   you have it, or a simulator run with `xcrun simctl io` or Maestro). Never
   draw or generate a screen.
3. Read the brand tokens from the app's theme file, not from memory.
4. Ask what the set is for: a replacement, or a test variant. A variant changes
   screenshots only, so a result can be attributed.

## 1. Audit the current set

Score each existing panel, then keep the table in the brief.

| Check | Plain-set symptom |
| --- | --- |
| Thumbnail read | At 110 px wide the headline is a grey line. |
| Claim | The caption names a screen ("Timeline") instead of what the user gets. |
| First three | Panels 1 to 3 look alike, so the search result shows one idea three times. |
| Rhythm | Every panel has the same background and the same phone position. |
| Evidence | The detail that proves the claim is 30 px tall inside the phone. |
| Thread | Nothing continues from one panel into the next. |

## 2. Story before layout

Write the strip as sentences first. Six to eight panels; ten only if every one
earns its place.

- **Panel 1** is the whole product in one line, on the brand colour.
- **Panels 2 and 3** are the two reasons people install. With panel 1 they are
  the only ones an iOS search result shows (up to three portrait panels, and
  only when there is no app preview video), and published scroll data, old and
  vendor-sourced as it is, puts the share of visitors who see panel 5 around
  one in ten.
- **A number panel is optional.** Use one only when the number is itself the
  benefit ("12 stickers in 30 seconds"). A figure the app merely displays (a
  running timer, today's total) is a screenshot detail, not a claim: "Asleep
  for 52:48" tells a parent nothing they would install for.
- **The differentiator** next: the thing competitors do not have.
- **Last panel** closes on the brand colour again.

Headline rules:

- Two voices. A short setup in the sans, then the payoff in the italic serif:
  "Know the / *last feed*". The italic word is what the panel is about.
- Two lines, at most four words in total. If it needs a comma it is too long.
- A benefit or an answer, not a screen name. No claim the product cannot show
  in the capture underneath it.
- Test each headline with "so what?". If the answer is "that is what the
  screen shows", rewrite it as what the user no longer has to do or wonder
  about ("No need to / *open the app*").
- No "best", "#1", "top", "new", prices, discounts, download counts, ratings,
  awards, testimonials or "download now" in artwork. Google Play's asset
  guidance names these; Apple's guidelines bar prices (2.3.7) and unverifiable
  claims (2.3.14) and want the app shown in use (2.3.3).
- Every locale gets the same two-voice split. Check the longest language
  (usually German or Greek) before fixing the type size.

## 3. Colour

Three panel grounds, taken from the brand, never invented:

| Ground | Role | How to pick it |
| --- | --- | --- |
| Brand | Panels 1 and last. The colour people will remember. | The app's action or accent colour at full strength. If it is pale, use its darkest brand shade. |
| Neutral | Most panels. Lets white UI cards stand out. | A warm off-white, a step warmer or darker than the app's own background, so lifted cards do not vanish. |
| Dark | One panel mid-strip, two at most. | The brand's darkest surface, not pure black. |

Plus one **spark**: a single warm accent used once in the strip, for the
italic line on the dark panel (or the number, if there is one). Pick it from an existing status or category token.

Rhythm: never two brand panels next to each other; a shared phone needs two
panels of the same ground. Typical six: brand, neutral, neutral, dark, neutral,
brand. Check contrast of headline on ground at 4.5:1 or better.

## 4. Type

- Sans: the app's own typeface, or a tight grotesque close to it, weight 700.
- Accent: one italic serif, regular weight, about 1.6 times the sans size.
- Sizes on a 1320 x 2868 panel: sans about 150 px, italic about 250 px, a
  number, if used, 500 px or more. The headline block takes the top quarter of the panel.
- Negative tracking on both (-0.02 to -0.035 em), line height just under 1.
- Fonts must be licensed for commercial use (SIL OFL is the safe default) and
  must have every glyph the locales need, in italic. Check the font's subsets
  before committing: many display serifs have Latin Extended (Polish, Turkish)
  and no Greek or Cyrillic. Pick a second italic serif for those scripts and
  note it in the brief, instead of letting the browser fall back silently.

## 5. Composition

Build one stage as wide as all panels (n x 1320 by 2868) and slice it.

**Two layers, or the seams lie.** Put each panel's ground and blobs in a
clipped background layer (`.panel { overflow:hidden }`), and its headline,
phones and cards in a separate content layer that is *not* clipped
(`.fg { position:absolute; left:i*1320px; width:1320px }`, rendered after all
backgrounds). If content lives inside the clipped panel, any phone or card that
crosses a boundary is cut off at the seam and never shows up on the
neighbour, which reads as a mistake on the store page. The template's
`deck.html` has the pattern: `P()` pushes the ground into `bgs[]` and returns
the content layer.

**Every boundary is a decision.** For each element, one of:

- **Inside**: at least ~40 px clear of every panel edge it does not run off.
  Running off the bottom edge is fine.
- **Continues**: crosses the seam on purpose, with a meaningful part (more
  than ~100 px and some UI) on each side, and the neighbour's layout leaves
  room for it: it must not hit that panel's headline or cards.

A sliver of 10 to 100 px poking over a seam, or an element cut flush at one,
is neither. Move or resize it until it is one of the two.

- **Tilt** the hero phone 5 to 8 degrees and let it run off the bottom edge.
  Alternate tilt direction down the strip; keep one or two phones upright.
- **Lift** the proof out of the phone: crop the card that carries the claim
  from the same capture, scale it to about 75% of the panel width, rotate it 2
  to 4 degrees against the phone, give it a soft shadow. One or two lifted
  cards per panel, three at most.
- **Share** one phone across a panel boundary once per strip (twice in ten).
  Both halves must work alone: each panel keeps its own headline and its own
  lifted card, because Google Play and web previews show panels with gaps and
  search results may cut the strip after three.
- **Fill the panel.** Below the headline, phone plus lifted cards should cover
  roughly two thirds of the area, and no empty band should be taller than
  about a sixth of the panel. Cards are the artwork: when a panel looks empty,
  enlarge the phone to 75 to 85% of the panel width, start it right under the
  headline, and add a second lifted card before adding decoration. Shared
  phones leave the outer half of each panel bare, so those panels need two
  cards each.
- Large soft shapes in a shade of the ground give depth. No stock
  illustrations, emoji or gradients-as-decoration.
- Neighbouring panels show different screens, and don't repeat a
  composition: if panel 8 has the phone on the right tilted +5 with a card
  bottom-left, panel 9 must not. Vary at least two of phone side, tilt
  direction, phone size and card position. Write the tilt sequence down
  before placing anything (e.g. -6, +5, upright, -4, +5 ...) and check it.
- A lifted card cropped from the same screen the phone shows must hang
  clearly off the phone, or sit over a different part of it. Laid over its
  own source content it reads as a double exposure.

## 6. Build and check

1. Render the stage with headless Chrome and slice it (`template/render.sh`). Web
   fonts need a virtual-time budget; without one the strip renders in a
   fallback font and still looks plausible, so look at the italic.
2. Output per locale: `01.png` to `0n.png` at 1320 x 2868, no alpha (Apple
   takes up to 10 per size; a 6.9" set covers the smaller iPhones).
3. Google Play is a separate build, not a resize. Its asset guidance (2 to 8
   phone screenshots, long side at most 2.3 times the short side, 1080 x 1920
   or larger for promotion eligibility) asks for taglines of at most 20% of
   the image and lists device imagery and rotated or skewed images as quality
   problems. So the Play stage keeps the grounds, the two-voice headline and
   the lifted cards, and changes three things: phones upright, headline block
   held to a fifth of the panel, no shared phone (Play shows panels with gaps
   and may resize them). Drop platform-only panels (Watch, Lock Screen,
   widgets, Siri). Re-read the Play help page before a release; it changes.
4. Review three renders, not one: the strip with gaps, panels 1 to 3 at 110 px
   wide, and each panel alone at full size. Reject on: unreadable headline at
   110 px, a half-phone panel that reads as a mistake, an empty band, lifted cards whose values
   contradict each other or the phone (captures taken at different times), wrong-locale UI, a status bar that is not
   9:41, text within 60 px of an edge.
5. Measure the seams, don't eyeball them. Before the visual review, dump
   every phone and card's bounding box per panel with headless Chrome
   (`template/seams.sh`: it opens the deck with `?measure=1`, which appends a
   `<pre>` of `getBoundingClientRect()` per `.phone`/`.crop` with its left,
   right and bottom margin against its panel, and reads it back with
   `--dump-dom`). Anything with a negative left/right margin must be a
   deliberate continuation, and anything between 0 and ~40 px gets moved.
   This catches in seconds what a 2000 px wide strip preview hides. Run it
   for every deck the set uses (iPhone, iPad, each screen of a foldable);
   each one has its own layout and they drift apart.
6. Run outbound copy rules on every headline (`no-ai-slop`).

## 7. Ship it as a test

A new look is a hypothesis. Do not replace a live set on the strength of
someone else's install numbers.

- What to expect: measured screenshot tests land between a few percent and
  about +30%, with the best published cases at +45 to +60%. Nobody has
  published a test that isolates the panoramic style. A several-fold jump in
  installs is a change in impressions (ads, featuring, a viral post), not in
  conversion.
- iOS: Product Page Optimization, the editorial set as one treatment against
  the current set, screenshots only, 50% of traffic. Limits: 3 treatments, 90
  days, one test at a time, no edits once it runs.
- Play: a store listing experiment, one variant, screenshots only. Use a
  localized experiment when each language has its own graphics.
- Size it first. To detect a +15% relative lift with 80% power you need about
  24,000 unique impressions per arm at a 3% baseline and about 14,000 at 5%
  (95% confidence; roughly a fifth fewer at 90%).
- Read the result as conversion rate (installs per product page view or
  impression) over the same period, never as raw installs before and after.
- If traffic cannot reach that inside the test window, say so and decide on
  judgement instead of reading a draw as a result.

## Deliverable

A brief (`editorial/README.md` in the assets repo) with: the audit table, the
strip as sentences, the palette with token names, the fonts with their script
coverage, the panel table (ground, headline, capture, lifted crop), what needs
a new capture, and the test plan. Then the rendered strip and the panel PNGs.
