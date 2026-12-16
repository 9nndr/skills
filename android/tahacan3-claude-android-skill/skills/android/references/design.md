# Designing the look of an app

Use this when the user has no designer and asks "what should it look like?", or when a screen works but looks
unfinished. The goal is a small set of decisions made once (color, type, shape, spacing, icon) and applied the same
way everywhere, not a custom design for each screen. For layout, dark theme and accessibility rules in code, see
[compose-ui.md](compose-ui.md); for the store graphics, see [monetization-and-growth.md](monetization-and-growth.md).

Ask the user for the feeling first, in one message, with a default: "calm, focused, playful, serious, premium?" and
"who uses it, and where (on the bus, at a desk, at night)?". Take the answers from `PLAN.md` if it exists. Do not
invent a brand story; a short, plain look beats an unplanned fancy one.

## 1. Decide once

| Decision | Default that works | Change it when |
|---|---|---|
| Color | One seed color, Material 3 tonal scheme generated from it | The brand already has a color |
| Type | System font (Roboto) plus the Material 3 scale | The brand needs a typeface; bundle at most two families |
| Shape | Material 3 default corner sizes | Rounder or sharper is part of the feeling |
| Spacing | A 4 dp grid; 8, 16, 24 dp for most gaps | Never; consistency matters more than the exact numbers |
| Icon | Simple glyph on a flat color, adaptive | The app has a recognizable object |

Write the decisions in the project's `CLAUDE.md` or `PLAN.md` (one line each), so later screens follow them.

## 2. Color

- Pick one seed color from the feeling: blue/indigo trusted and calm, green health and money, orange/red energy and
  urgency, purple creative, near-black or deep neutral premium. Avoid a rainbow: one primary, one neutral family, and
  semantic colors only where meaning needs them (error, success, warning).
- Generate both schemes from the seed with the Material Theme Builder (or `dynamicColorScheme` if the app should follow
  the wallpaper on Android 12+). Paste the tones into `Theme.kt`; do not pick the 30 roles by hand.
- Use roles, not hex values, in screens: `MaterialTheme.colorScheme.primary`, `onSurface`, `surfaceContainer`. A
  literal color in a screen is a dark-theme bug waiting to happen.
- Rough balance: neutral surfaces for most of the screen, primary for the one main action and the selected state,
  accent rarely. If three things shout, nothing does.
- Contrast: body text 4.5:1, large text (18 sp, or 14 sp bold) and icons and borders 3:1, in both themes. Meaning
  never lives in color alone: pair it with an icon or a word (red text alone for "overdue" fails color-blind users).
- Dark theme is its own scheme, not inverted colors: dark gray surfaces (not pure black unless you want OLED-black as
  an option), lighter and less saturated primary, text at about 87% white for body.

## 3. Type

Material 3 scale in sp (the default `Typography()`): display 57/45/36, headline 32/28/24, title 22/16/14, body
16/14/12, label 14/12/11.

- Use few styles: screen title, section title, body, secondary body, label. Four or five sizes cover most apps.
- Body text 16 sp for anything read for more than a line; 14 sp only for dense lists. Never below 12 sp.
- Hierarchy comes from size and weight, then color; do not use more than two weights on one screen.
- Always `sp` for text, never `dp`, so system font size works. Test at 1.3x and 2.0x (see section 7); wrapped or
  clipped text at large sizes is the most common visual bug.
- Lines of text 40 to 75 characters wide read best; on tablets cap the content width instead of stretching.
- Fonts: bundle them in `res/font` (remote fonts leak the user's IP and need network). A custom font is a branding
  choice, not a quality one.

## 4. Layout and spacing

- Screen margin 16 dp on phones, 24 dp or more from the medium window class. Between related items 8 dp, between
  groups 16 to 24 dp. Equal gaps look planned; random gaps look careless.
- Group related things closer than unrelated things (proximity does most of the work lines and boxes do).
- Window size classes: compact under 600 dp wide, medium 600 to 839, expanded 840 and up. Design the compact layout
  first, then decide what changes at medium and expanded (a list-detail pane, a navigation rail).
- One primary action per screen: filled button or FAB. Secondary actions are tonal or outlined; tertiary are text
  buttons. Destructive actions are never the most prominent and sit away from the confirm action.
- Navigation: a bottom navigation bar for 3 to 5 top-level places of equal weight; a navigation rail from medium
  width; a drawer only for many destinations. Do not hide the main places behind a menu.
- Lists: one line of meaning per row, consistent leading element (icon or avatar), trailing element only for one
  action or state. Dividers only where the spacing alone does not separate.
- Touch targets 48 dp at least, with 8 dp between neighbors.

## 5. Every screen has five states

Design them together with the happy path; this is what separates a prototype from an app.

| State | Do |
|---|---|
| Empty | Say what the screen is for and put the first action in it ("No trackers yet" + "Add your first tracker") |
| Loading | Show the layout's shape (skeleton) or a progress indicator after about 300 ms; never a blank screen |
| Error | Say what happened in plain words and what the user can do; keep a retry button; keep old data visible if you have it |
| Partial / offline | Show what you have, with a quiet "offline" note; do not block |
| Content | The happy path, with realistic long names, many items and large numbers |

Also design: the first run, permission requests with a
reason in your own words before the system dialog, and confirmation for destructive actions (prefer undo to "Are you
sure?").

## 6. Icon, splash and store graphics

- App icon: adaptive icon on a 108 dp canvas; keep the important part inside the central 66 dp circle, because the
  launcher masks the edges. One simple shape, high contrast, no text, no tiny details. The starter has background
  color, foreground vector and a monochrome layer (themed icons on Android 13+): replace all three, keep the
  monochrome one as a single-color silhouette.
  monochrome one as a single-color silhouette.
- Icon from a generated picture: cut the background out first, scale the subject to about 65% of the 432 px
  canvas (108 dp at 4x), save it as `drawable-nodpi/ic_launcher_foreground.webp`, point `<foreground>` at it and
  delete the placeholder vector. Make the monochrome layer from the same picture with alpha =
  `alpha * clip(1.3 - luminance, 0.25, 1)` (dark details stay solid, light areas turn see-through) and save it
  losslessly. Preview both on the background color inside a circle mask before building.
- Splash: the system splash (`androidx.core:core-splashscreen`) shows the icon on a color; keep it that way instead of
  building a custom splash screen that delays the first screen.
- Play Store: icon 512 x 512 px PNG, feature graphic 1024 x 500 px, phone screenshots (2 to 8, sides between 320 and
  3840 px, longest side at most twice the shortest). Check the current limits in Play Console before exporting.
- Screenshots sell the first three seconds: show the main value with real-looking data, a short caption of 3 to 6
  words per image, and the same visual style across all of them. Details in
  [monetization-and-growth.md](monetization-and-growth.md).

## 6a. Building screens from generated art

When the look comes from a generated mockup (frames, signs, buttons, medals drawn as pictures), the mockup is the
spec. Place its pieces; do not redraw them with shapes in code, because users see the difference at once.

- Ask the image tool for the pieces, with the mockup attached as reference: each frame or sign as one piece together
  with its vines, leaves and trim (never split decorations from the board they grow on), no text inside, plain middle
  strips on every edge, straight-on view, wide gaps between pieces, on a flat magenta (`#FF00FF`) background.
- Ask for the night version the same way, also on magenta. Dark or navy backgrounds leave halos that show on a dark
  theme. Every piece needs its own day and night file; one leftover day piece on the night screen is noticed.
- Cut with a color-distance key from magenta, then pull the threshold tighter for dark pieces and check the edges on
  the darkest background the app uses.
- Stretch a board by its plain strips only: keep the four corners at their real aspect and repeat or stretch the
  middle strip (a nine-slice). Scale to the width for cards, to the height for bars and headers, so vines never get
  cut off mid-leaf.
- Measure content insets from the art itself (the inner groove of a progress plank, the cream area of a card) and
  place content in that rectangle; the fill of a progress bar stays inside the groove and its knob sits at the
  fill's end.
- Long numbers: shorten from 10,000 up with a localized string (`%dK` in English, `%dB` in Turkish) so pills and
  medal columns never grow past the art.

## 7. Check it on a screen

Screens are judged by eye, so look at them. On the emulator:

- Light and dark theme: `adb shell cmd uimode night yes` / `no`.
- Large text: `adb shell settings put system font_scale 1.3`, then `2.0`; reset with `1.0`.
- Small and large screens: a phone, a tablet or foldable emulator, and landscape.
- A long language (German or Finnish strings are about 30% longer than English) and a right-to-left language if you
  plan to support one.
- Squint test: blur your eyes or shrink the screenshot; the primary action and the title should still stand out.

Then review against this list: one primary action, at most two fonts and five sizes, no literal colors, 4.5:1 text
contrast, 48 dp targets, five states present, and the same spacing rhythm on every screen. Fix what fails before
adding polish.

## 8. Where to change it in the starter

- Colors and shapes: `ui/theme/Theme.kt` (both schemes) and `res/values/colors.xml` (icon background).
- Type: pass your own `Typography` in `StarterTheme`; the default is Material's.
- Icon: `res/drawable/ic_launcher_foreground.xml` and `res/mipmap-anydpi/ic_launcher.xml`.
- Rebranding checklist, all of it: both schemes in `Theme.kt`; `window_background` in `res/values/themes.xml`
  and `res/values-night/themes.xml` (the first frame before Compose draws, still the starter's color if forgotten);
  `ic_launcher_background` in `colors.xml`; the icon files. A seed color is rarely a good button color: white text on
  a light green like `#6FAE5B` is only 2.7:1, so use a deeper tone of the same hue for `primary` (about 5:1) and keep
  the seed for art and containers.
- A bundled variable font (one `.ttf` with a weight axis) needs one `Font` per weight:
  `Font(R.font.nunito, weight, variationSettings = FontVariation.Settings(FontVariation.weight(weight.weight)))`
  (`@OptIn(ExperimentalTextApi::class)` on older Compose), collected in one `FontFamily` and copied into every style
  of `Typography().copy(...)`.
- App name and user-facing text: `res/values/strings.xml` (and one folder per language).
