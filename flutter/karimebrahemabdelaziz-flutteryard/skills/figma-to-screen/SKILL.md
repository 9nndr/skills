---
name: figma-to-screen
description: Build a complete Flutter screen from a Figma frame — decompose it into components, reuse what the design system already has, build only what is missing into the feature's presentation/widgets/, compose the screen, and verify it against the design. Use when asked to build or implement a screen or page, when given a Figma link to a frame rather than a single component, or when a design covers more than one component.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# figma-to-screen — a frame in, a composed screen out

The failure mode this skill exists to prevent: a 600-line screen file that inlines every row, card
and chip, rebuilds three components the design system already had under slightly different names,
and buries a fourth — genuinely reusable — where no other screen will ever find it.

A screen is a **composition problem before it is a drawing problem.** The work is deciding what
already exists, what must be built, and where each new piece belongs.

## When this applies

- "Build / implement this screen" — a Figma link to a **frame**, not a component.
- A design that covers more than one component.
- An existing screen being brought back in line with a redesign.

**Not** a single component — that is `flutteryard:figma-to-widget`, which this skill calls per
component. **Not** the data, domain, state or routing behind the screen — that is
`flutteryard:feature`, whose presentation layer this skill fills in. **Not** motion — hand any
animated node to `flutteryard:motion-from-video`.

## Prerequisites — check, don't assume

1. `.flutteryard/profile.md` exists → else `flutteryard:onboard`. Read `structure`, `state`, `routing`.
2. `.flutteryard/design-system.md` fresh (<14 days) → else `flutteryard:design-system`.
3. Figma MCP connected → else stop and ask. A screen inferred from a screenshot description is
   guesswork at six times the scale of a single component.

## Step 1 — Inventory the catalogue first

Half of "build this screen" is already built. Find out before generating anything.

```bash
find . -name "*.stories.dart" -not -path "*/build/*"     # v4 catalogue
grep -rl "@UseCase(" --include=*.dart . | head -30       # v3 catalogue
ls lib/design_system/*/                                  # shared components
```

Then `get_code_connect_map` on the frame: any node already mapped to a code component is
**authoritative** — use the mapping, never build a second one.

## Step 2 — Extract the frame

Same Figma MCP calls as `flutteryard:figma-to-widget`, with one difference in emphasis:
**`get_metadata` carries the weight here.** It returns the layer tree — the design's own
decomposition, including which groups repeat and what the designer called them. Read it before
inventing a structure of your own.

Take `get_screenshot` twice: once for the whole frame, then per component as you build it.

## Step 3 — Write the component ledger

Before any code, list every distinct element in the frame and resolve each one. Repeats collapse to a
single row — three cards with different content are one component with three sets of arguments.

**This ledger is the deliverable of the thinking step.** Show it to the user before building.

| The component | Resolution |
|---|---|
| Matches something in the catalogue | **Reuse.** Even if the Figma layer name differs — match on shape and role, not label |
| Matches with a small gap | **Extend it** with a parameter. A second near-identical component is a defect |
| Specific to this screen | **Build** into `presentation/widgets/` |
| Generic, with obvious other callers | **Ask.** Promotion into the design system is a decision, not a side effect |

## Step 4 — Placement, which is the rule this skill enforces

```
lib/features/<feature>/presentation/
├── <feature>_screen.dart          the composition — this skill's main output
├── widgets/<component>.dart       every NEW component this screen needed
├── widgets/<component>.stories.dart   or @UseCase — Gate 1, not optional
└── <feature>_controller.dart      per the profile's `state`
```

> **New screen components go in `presentation/widgets/` of the feature that owns the screen.**
> Not in the screen file. Not in `design_system/` because they "might be reused".

`design_system/` is for components with **many callers**. A one-caller component placed there is a
shared-surface change nobody asked for, and it will not be maintained. Promotion later is a
deliberate move — surface it, let the user decide.

## Step 5 — Build the missing components

Each one follows `flutteryard:figma-to-widget` in full — token accessors only, directional insets,
semantics, const, data via **parameters**. A screen widget that reaches into a provider cannot be
catalogued, cannot be golden-tested in isolation, and is not a component.

Every new widget gets a story with real states — longest text, empty, error — in every mode. The
`require-story-for-widget` hook flags a widget without one, and Gate 1 does not pass without it.

## Step 6 — Compose the screen

The screen file **arranges**; it does not draw.

- Data comes from the controller/bloc per the profile's `state`; children take parameters.
- No business logic in `build`. No network call, no formatting rule that belongs in domain.
- Scroll, safe area, keyboard inset, and empty/loading/error states are the screen's job — they are
  usually absent from the Figma frame and are the most common omission.
- Wire the route the way `routing` already does it.

If `build` passes ~80 lines or nests beyond ~4 levels, a widget wants extracting into `widgets/`.

## Verification gate

```bash
dart analyze                                                    # Gate 0
dart run ${CLAUDE_PLUGIN_ROOT}/skills/architecture/scripts/check_layers.dart lib
flutter test                                                    # Gates 1 + 4

# no design literals anywhere in the new files
grep -nE "Color\(0x|Colors\.[a-z]|fontSize: *[0-9]|BorderRadius\.circular\([0-9]" <new files>

# nothing screen-specific leaked into the shared surface
git status --porcelain lib/design_system/
```

**Pass:** analyze clean, 0 layer violations, goldens and a11y matchers green for every new widget,
zero grep hits, and `design_system/` untouched — or touched only by a promotion the user approved.

Report as:

```
Screen:  CheckoutScreen       lib/features/checkout/presentation/checkout_screen.dart
Figma:   node 812:44          7 components resolved, 3 built

Reused   PrimaryButton        design_system/buttons/primary_button.dart
Reused   QuantityStepper      design_system/inputs/quantity_stepper.dart
Extended PriceRow             +strikethrough param, 1 new scenario
Built    CheckoutSummaryCard  features/checkout/presentation/widgets/
Built    DeliverySlotPicker   features/checkout/presentation/widgets/
Built    PromoCodeField       features/checkout/presentation/widgets/

Gate 0   PASS  analyze clean · 0 layer violations
Gate 1   PASS  3 new widgets, 11 scenarios, 24 goldens, a11y matchers pass
Gate 2   PASS  matches node 812:44 · RTL verified · 0 hardcoded values
Gate 5   SKIP  no device attached — not run, and not assumed

⚠ PromoCodeField is the third promo-code input in the app (cart, checkout,
  order-detail). Kept local as instructed. Worth promoting to design_system?
```

## Anti-patterns

- **The mega-screen.** Everything inline in one `build`. The Figma layer tree already told you where
  the seams are.
- **Rebuilding what exists** because the Figma layer was called `Btn/Primary/L` and the code calls it
  `PrimaryButton`. Match on role, not name.
- **Speculative promotion.** Putting a one-caller component in `design_system/` "so it can be reused".
- **Skipping stories for screen widgets** on the grounds that they are not design-system components.
  Gate 1 applies to every widget.
- **Transliterating `get_design_context`.** It is React/Tailwind-shaped; it produces `Container` soup.
- **Building only the happy state.** The frame shows populated content; real screens are empty,
  loading, offline, and error too.
- **Hardcoding "just for the screen".** The token rule does not weaken because the file is a screen.
