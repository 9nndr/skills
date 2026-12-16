# Examples

One worked example per skill and per agent. They all run against the same imaginary project so the
pieces connect: **Souq**, an Arabic-first shopping app — RTL, feature-first, Riverpod + go_router,
Widgetbook v3, goldens via Alchemist, FVM-pinned to Flutter 3.35.2.

Output blocks are illustrative of the *shape* a report takes, not transcripts.

---

# Skills

## Foundation

### `onboard`

Learns the project and writes `.flutteryard/profile.md`. Run it first, once per repo.

> **You say:** `/flutteryard:onboard`

Detects the toolchain, dependencies, structure, and verification surfaces; records a real analyze +
test baseline; never guesses a field it didn't observe.

```
Flutter 3.35.2 (fvm-pinned) · feature-first · riverpod + go_router · freezed
Widgetbook v3, 41 use-cases, Cloud configured
Design tokens: lib/theme (3 ThemeExtensions) — Figma file not linked yet
Tests: 142 pass, 61% coverage · goldens via alchemist · no integration_test
Maestro: installed, no flows yet
Baseline: analyze clean

⚠ 12 widgets under lib/features/checkout have no use-case — Gate 1 blind spot.
⚠ auth/ uses setState while the rest uses riverpod — mixed. Deviation, or cleanup?

Wrote .flutteryard/profile.md
```

Those two warnings are the point. Neither is in the code's comments or its git history.

---

### `design-system`

Syncs Figma variables against your Dart tokens and writes the join.

> **You say:** `sync our design tokens, the brand colour changed last week`

Pulls `get_variable_defs` from Figma, reads the `ThemeExtension` classes, and reconciles — the
**drift** section is where the value is.

```
Synced 47 tokens from Figma AbC123 → lib/theme

Colour 18 · Spacing 9 · Typography 12 · Radius 5 · Motion 3

⚠ DRIFT  color/brand/primary   Figma #2F6BFF   Dart #2F6AFF
⚠ IN FIGMA, NOT IN DART  color/state/warning-subtle
⚠ IN DART, NOT IN FIGMA  colors.legacyAccent — 0 usages, deletion candidate

Unresolved drift is listed, not averaged. Which is authoritative?

Wrote .flutteryard/design-system.md · profile design_system.synced = 2026-08-15
```

Never silently "fixes" drift. Sometimes the code is right and Figma wasn't updated.

---

## Design → code

### `figma-to-widget`

The headline flow. Figma node in, catalogued and verified widget out.

> **You say:** `build the quantity stepper from Figma node 412:88`

Reads the existing catalogue first, pulls the node, builds from token accessors only, catalogues it,
then diffs the render against the design.

```
Widget:  QuantityStepper    lib/design_system/inputs/quantity_stepper.dart
Figma:   node 412:88        designLink set on all 6 scenarios
Tokens:  9 mapped, 0 hardcoded

Gate 0  PASS  analyze clean
Gate 1  PASS  18 goldens (3 states × 2 themes × 3 viewports), 4 a11y matchers
Gate 2  PASS  matches node 412:88 · RTL verified
Gate 3  N/A   no motion in this component

⚠ Design uses #F4F4F5 for the disabled track; no token exists for it. Used
  colors.surfaceDisabled (#F4F4F6) — 1-unit delta. Confirm, or add the token?
```

The judgement call is surfaced. You can accept a 1-unit delta; you can't accept one you were never told about.

---

### `figma-to-screen`

A whole frame, not one component. Decides what to reuse, builds only what's missing, and puts it
where it belongs.

> **You say:** `build the checkout screen from Figma node 812:44`

The step that matters happens before any code: it reads the Widgetbook catalogue, reads the Figma
layer tree, and produces a **ledger** — every distinct element resolved to reuse, extend, or build.
New components land in the feature's `presentation/widgets/`, not in `design_system/` and not inlined
into the screen file.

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

Three of seven components were already built. An agent that skipped the ledger would have shipped
three duplicates and a screen nobody can maintain.

---

### The widget guardrail

Not a skill — two hooks, so it applies to whatever built the widget.

> **You say:** `add a delivery slot picker to checkout`

`widget-structure` runs on the write; `widget-gate` runs when the agent tries to finish.

```
✋ blocked on write — delivery_slot_picker.dart

  lib/features/checkout/presentation/widgets/delivery_slot_picker.dart:14
    [widget-function] method `_buildSlot` returns Widget — a widget-returning
    method rebuilds with its parent every time and can never be const.

  lib/features/checkout/presentation/widgets/delivery_slot_picker.dart:41
    [single-widget] this file declares 2 widgets (DeliverySlotPicker,
    _SlotChip) — one widget per file. Move `_SlotChip` to its own file.

… agent extracts SlotChip into slot_chip.dart, then tries to finish …

✋ Gate 1 has not passed. 3 gap(s) in the widgets this task changed.

  slot_chip.dart:3       [missing-story]  `SlotChip` has no Widgetbook entry
  slot_chip.dart:3       [missing-golden] not covered by any golden test
  widgetbook/main.dart:1 [locale-coverage] LocalizationAddon does not cover ar
                          — the profile says this app ships en, ar
```

Note `_SlotChip` became `SlotChip`: Dart privacy is per-library, so a widget in its own file cannot
stay private — and a public widget is a catalogue entry. One structural rule cascades into two more
artifacts, which is the intended cost, not a side effect.

---

### `widgetbook`

Owns Gate 1 — the catalogue that goldens and accessibility run against.

> **You say:** `the OrderStatusChip has no use-case, add one`

Detects v3 vs v4 from the profile, reads a neighbouring story to match conventions, then covers the
states that actually break layouts.

```
lib/features/orders/widgets/order_status_chip.stories.dart  (v3 @UseCase × 6)

  Pending · Confirmed · Shipped · Delivered · Cancelled
  + 'longest label' — "قيد المراجعة من قبل التاجر" (26 chars, wraps at 320px)

Modes: light/dark · ar-SA (RTL) + en-US · 3 viewports · textScale 2.0
designLink → node 88:412

Gate 1  PASS  60 goldens, 4 a11y matchers
⚠ At textScale 2.0 the chip clips at 320px. Fixed height 24 → min-height.
```

`'Lorem ipsum'` would have passed and hidden that clip.

---

### `widget-craft`

Refactors widgets **provably** — the gate is goldens *unchanged*.

> **You say:** `CheckoutSummary is 214 lines, clean it up`

```
Refactor: CheckoutSummary (214 → 3 widgets, 68 lines)
  const constructors: 4 added
  _buildRow() methods → 2 widget classes   ← these could never be const
  hardcoded values: 7 → 0
  left/right → directional: 5

Gate 0  PASS  analyze clean
Gate 1  PASS  12 goldens UNCHANGED, 4 a11y matchers pass  ← behaviour preserved

Found but did NOT fix: the VAT line rounds before summing, so totals can be
1 halala off. That's a behaviour change — reporting it separately.
```

A refactor that also fixes a bug is impossible to review and impossible to revert.

---

## Motion

### `motion-from-video`

The other headline flow. Ends when *you* say it does.

> **You say:** *[attaches `cart-sheet.mp4`]* `build this sheet animation`

**Iteration 0 — the spec, before any code:**

```
Cart sheet — entrance. Total 420ms. Trigger: tap #cart_open_button.
Cancel: drag down >30% → reverse at 200ms.

| Phase   | Property   | From → To     | Start | Dur   | Curve        |
| scrim   | opacity    | 0 → 0.4       | 0ms   | 120ms | easeOut      |
| sheet   | translateY | 100%h → 0     | 80ms  | 280ms | easeOutCubic |
| content | opacity    | 0 → 1         | 300ms | 120ms | easeIn       |
| items   | translateY | 12 → 0        | 300ms | 180ms | easeOut, 40ms stagger |

Uncertain: possible ~4px overshoot at 340ms — hard to tell at 60fps. Flagging.

Confirm before I implement?
```

**Iterations 1–3 — build, run, compare, ask:**

```
Iteration 2 · iPhone 16 Pro / iOS 18.4 · profile mode
  Changed: easeOutCubic → SpringSimulation(stiffness 500, damping 30)
  Measured: settles at 372ms vs reference 340ms

  → build/motion/compare.mp4  (side-by-side)
  → build/motion/act_sheet.png (contact sheet, phase boundaries)

  Verdict?  [ Approved · Timing off · Easing off · Structure wrong ]
```

```
Gate 1  PASS  6 goldens — closed, mid, open × light/dark
Gate 3  PASS  .maestro/cart_sheet.yaml green, incl. mid-flight cancel
              USER APPROVED on iteration 3
Gate 5  PASS  no frames >16.7ms during the transition
```

If you never approved, Gate 3 is reported **open** — not done.

---

### `maestro`

Drives and records the app on a real device. Gate 3's mechanics.

> **You say:** `verify the checkout flow works on the simulator`

```
Device: iPhone 16 Pro / iOS 18.4 (profile mode)
Flow:   .maestro/checkout.yaml — 11 steps, green

  launchApp(clearState) → seed cart → tapOn #checkout_submit
  → extendedWaitUntil #order_confirmation (4.2s)
  → assertVisible #order_number

Artifacts: build/maestro/checkout.mp4 · 4 screenshots

⚠ #promo_code_field has no Semantics identifier — had to target by text,
  which breaks the moment this screen is localised. Same defect makes
  labeledTapTargetGuideline fail in Gate 1. Fix the widget, not the flow.
```

Maestro sees the accessibility tree, so a hard-to-target element is usually an accessibility defect.

---

## Structure

### `architecture`

Defines boundaries, then enforces them with a script.

> **You say:** `is our architecture still holding?`

```
Structure: feature-first, 7 features, core + design_system shared
Layering:  FAIL  check_layers.dart — 3 violations across 312 files

lib/features/checkout/presentation/summary.dart:4   [feature-encapsulation]
  reaches into cart/data — move the shape to a domain entity or a barrel
lib/features/orders/domain/order.dart:1             [domain-purity]
  imports package:flutter for Color — move the mapping to presentation
lib/features/cart/presentation/cart_page.dart:2     [relative-import]
  '../../../core/net.dart' — use a package: import so the boundary is visible
```

Real script, real exit code. Wire it into CI — a boundary checked only at review time erodes.

---

### `state-management`

Follows whatever the project uses; enforces the invariants that apply to all of them.

> **You say:** `the orders list rebuilds the whole screen when the badge count changes`

```
Cause: OrdersScreen does ref.watch(ordersProvider) and reads .badgeCount.
       Every list mutation rebuilds the entire screen subtree.

Fix:   ref.watch(ordersProvider.select((s) => s.badgeCount))
       + extracted OrdersList into a const-constructible widget

Gate 0  PASS  analyze clean, riverpod_lint clean
Gate 4  PASS  + new test: rebuild-scope

  var buildCount = 0;
  // add an order, pump
  expect(buildCount, 1);   // the badge did NOT rebuild the list

Also found: OrdersState has isLoading + error + data as three fields, so
"loading with an error" is representable. That's your stuck-spinner bug.
Sealed class proposed — want it?
```

The rebuild test is the difference between "I used select" and "select is working".

---

### `feature`

Scaffolds a vertical slice that compiles, tests, and catalogues on first run.

> **You say:** `add an order tracking feature`

```
Feature: order_tracking       12 files, mirroring features/checkout

Gate 0  PASS  analyze clean
Layers  PASS  0 violations
Gate 1  PASS  3 widgets, 9 scenarios, 18 goldens, a11y matchers pass
Gate 4  PASS  7 tests (4 domain, 2 controller, 1 widget)

Stubbed for you: OrderTrackingRemoteSource.fetch() returns a fixture.
Skipped deliberately: no use-case classes — this feature has one read path,
so a repository interface is enough. Ceremony is cost.
```

Green on the scaffold *before* any feature logic goes in.

---

## Verification

### `test-strategy`

Decides what to test, at the cheapest level that catches it.

> **You say:** `coverage on checkout is low, fix it`

```
Gate 4  PASS  38 tests (29 unit, 6 widget, 3 golden) — 1.9s
              changed-file coverage 84% (was 61%)

Added at the cheapest level that catches the bug:
  unit    VAT rounding, incl. the 1-halala case widget-craft found
  unit    coupon expiry boundary (23:59:59 Riyadh, not UTC)
  unit    CheckoutState transitions — including the invalid ones
  widget  submit button disabled while in flight

Deliberately NOT covered:
  CheckoutRemoteSource retry backoff — needs a fake clock. Filed as
  a follow-up rather than putting a sleep in the suite.
```

An honest gap beats a padded number.

---

### `golden-tests`

Visual regression, plus the discipline that keeps it meaningful.

> **You say:** `goldens pass locally but fail in CI`

```
Cause: goldens generated on macOS, CI runs Linux. Font rasterisation differs
       by 1–2px on every glyph edge. Not a code defect.

Fix: generate goldens in the CI container. One set, not two.
     + flutter_test_config.dart now loads the real Cairo/Tajawal faces —
       Arabic was falling back and the metrics were wrong.

Gate 1  PASS  84 goldens, same output on both platforms

Separately: textContrastGuideline fails on OrderStatusChip/cancelled.
colors.stateError #DC2626 on colors.surfaceSubtle #F4F4F6 = 3.9:1, below
WCAG AA 4.5:1. That's a design-token defect — reporting it, not nudging
the colour to make the test green.
```

---

### `code-review`

Independent review where every finding must reproduce.

> **You say:** `/flutteryard:code-review` *(on the cart sheet branch)*

```
lib/features/cart/presentation/cart_sheet.dart:84   [correctness]
  context.read after `await _repo.submit()` with no mounted check — the
  sheet can be disposed mid-request; throws on a slow network.
  Repro: dart analyze → use_build_context_synchronously at 84:7

lib/features/cart/presentation/cart_sheet.dart:31   [design-system]
  Hardcoded Color(0xFF2F6BFF) → context.colors.brandPrimary.
  Repro: grep -n "Color(0x" lib/features/cart/presentation/cart_sheet.dart

lib/features/cart/presentation/quantity_stepper.dart  [verification-gap]
  New public widget, no story. Gate 1 not met — 4 states uncovered.
  Repro: find . -name "quantity_stepper.stories.dart" → no results

Gate 0 PASS · Gate 1 FAIL (1 widget) · Gate 3 N/A · Gate 4 PASS · Layers PASS
```

Three findings, three reproductions. No suspicions.

---

### `perf-audit`

Numbers before, numbers after.

> **You say:** `the order list scrolls badly on Android`

```
Surface: order list scroll · Pixel 8 · profile mode

BEFORE  worst frame 41.2ms · 14 dropped / 120 · RASTER-bound
AFTER   worst frame  9.8ms ·  0 dropped / 120

  1. ClipRRect per row → BorderRadius on the row decoration  (raster 31→11ms)
  2. itemExtent: 72 on the ListView                          (ui     12→7ms)
  3. RepaintBoundary around the animated badge               (raster 11→9.8ms)

Gate 1  PASS  goldens unchanged — no visual change
Gate 5  PASS

Not the cause: the first-scroll stutter you mentioned is shader compilation.
Only reproduces on a cold profile/release run. This app is on Impeller, so
it should already be gone — check you weren't testing a debug build.
```

Establishing raster-bound vs UI-bound *before* changing code is what stops a wasted day.

---

## Ship

### `release`

Prepares a build you can still debug in three months.

> **You say:** `cut 1.4.0 for the stores`

```
Release 1.4.0+142 · prod flavor · Flutter 3.35.2

Gate 0  PASS  analyze clean
Gate 1  PASS  312 tests, 84 goldens
Gate 3  PASS  4 critical Maestro flows green against the RELEASE build on device
Gate 4  PASS
Build   PASS  appbundle 24.1MB (+0.3), ipa 31.8MB (+0.4)
              obfuscated, symbols at build/symbols/1.4.0+142 → Crashlytics
Config  PASS  prod endpoints verified in the artifact; no secrets in source

⚠ Not verified: iPad layouts — no iPad in the device list this session.
```

A green build command is not a working app. The release artifact was installed and launched.

---

# Agents

Agents are *who does the work*. Skills are *how it's done*. An agent loads the relevant skills, then
works under boundaries written into its own file — most importantly, **build agents cannot review
their own work.**

### `flutter-architect`

> **You say:** `we're adding a loyalty programme — where should it live?`

Proposes structure, then proves the boundary with `check_layers.dart`. Won't propose migrating a
working architecture; makes the case once with cost included, then respects the answer.

### `flutter-engineer`

> **You say:** `implement the coupon redemption endpoint and wire it to checkout`

Reads an existing feature end to end first and matches it. Domain stays pure Dart; DTO→entity mapping
at the boundary; async state as one type. Not done until analyze, layers, stories, and tests are green.

### `flutter-ui-engineer`

> **You say:** `implement the new product card from Figma`

Token accessors only — a literal `Color` is a defect, not a shortcut. Checks the catalogue before
building, because half of "build this component" is already built. Hands motion to the motion engineer.

### `flutter-motion-engineer`

> **You say:** `the pull-to-refresh feels wrong, here's how it should look` *[video]*

Spec first, confirmed before code. One controller with `Interval`s, interruptible, motion tokens.
Verifies in **profile mode** on a named device, records the mid-flight cancel, and never self-certifies.

### `flutter-test-engineer`

> **You say:** `three tests are flaky in CI, fix them`

Diagnoses *is the test wrong or is the code wrong* before touching anything — changing an assertion to
match current behaviour is how a suite stops catching regressions. No sleeps, no `DateTime.now()`.

### `flutter-reviewer`

> **You say:** `review the loyalty branch before I merge`

Has **no write tools by design** — it reports, it doesn't edit. Every finding cites `file:line` plus
the command that demonstrates it. Looks hardest at verification gaps, and will say when a diff is fine.

### `flutter-perf-engineer`

> **You say:** `startup takes 3.4 seconds on a mid-range Android`

Profile mode only. Establishes UI-bound vs raster-bound before changing code, fixes one thing at a
time, re-measures. Reports Gate 5 **SKIPPED** rather than presenting a plausible optimisation as a fix.

---

## The pattern across all of them

Every example above ends the same way: a gate line with a real command result, and an explicit note
about what *wasn't* done — the deferred test, the unverified iPad, the drift left unresolved, the bug
found but not fixed.

That's the deliverable. Not the code — the code plus an honest account of how far it's actually been
verified.
