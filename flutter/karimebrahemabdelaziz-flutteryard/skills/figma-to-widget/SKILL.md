---
name: figma-to-widget
description: Build a Flutter widget from a Figma design using the project's live design tokens, catalogue it in Widgetbook, and verify it against the design. Use when asked to implement a design, build a component from Figma, turn a design node/link into a widget, or match a screen to its mockup. Handles the full loop — Figma MCP extraction, token-only implementation, story authoring, goldens, a11y, and visual diff back to the design node.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# figma-to-widget — design in, verified widget out

The failure mode this skill exists to prevent: a widget that *looks* right in the screenshot the
agent was given, built from hardcoded values, with no story, that drifts from the design system the
first time a token changes.

The loop is: **learn the system → extract the node → build from tokens → catalogue → verify against
the design → iterate.**

## When this applies

- "Build this component from Figma" / a Figma link or node id is provided.
- "Make this screen match the design."
- A design changed and the widget must be brought back in line.

## Prerequisites — check, don't assume

1. `.flutteryard/profile.md` exists → else `flutteryard:onboard`.
2. `.flutteryard/design-system.md` is fresh (<14 days) → else `flutteryard:design-system`.
3. Figma MCP connected → else stop and ask. Building a design from a description of a screenshot is
   guesswork; say that plainly rather than producing a plausible-looking approximation.

## Step 1 — Learn the system before generating anything

This is the step agents skip, and skipping it is why generated UI looks foreign in an existing app.

```bash
find . -name "*.stories.dart" -not -path "*/build/*"     # v4 catalogue
grep -rl "@UseCase(" --include=*.dart . | head -30       # v3 catalogue
```

From the existing catalogue, learn:

- **What already exists.** Half of "build this component" requests are already solved by a component
  in the catalogue with different args. Check before building. A duplicate button is a net negative.
- The project's composition idioms, naming, and constructor conventions.
- The legitimate Modes (themes, locales, breakpoints).

Also run `get_code_connect_map` — if the Figma node is already mapped to a code component, that
mapping is authoritative. Use the mapped component; don't build a second one.

## Step 2 — Extract the node

| Tool | What you get | Use it for |
|---|---|---|
| `get_screenshot` | PNG of the node | **The visual reference.** Get this first and actually look at it |
| `get_variable_defs` | Colours/spacing/typography/radii in the selection | Map to Dart tokens |
| `get_metadata` | Sparse XML: layer ids, names, types, positions, sizes | Structure and hierarchy |
| `get_design_context` | Generated code for the node | **Read for structure and measurements — never paste** |
| `download_assets` | Icons/images (SVG/PNG) | Real assets, not approximations |
| `get_motion_context` | Keyframes, easing curves | If the node animates → hand to `flutteryard:motion-from-video` |

**`get_design_context` returns React/Tailwind-shaped output.** It is a description of the design's
structure and measurements, not Flutter code. Read it to understand nesting and spacing, then write
idiomatic Flutter. Transliterating it produces `Container`-nested soup that no Flutter engineer would
write and that the linter will flag.

## Step 3 — Map every value to a token

For each value in `get_variable_defs`, find its Dart accessor in `.flutteryard/design-system.md`.

- **Found** → use the accessor.
- **Not found** → **stop and ask.** Either the token map is stale (re-run `flutteryard:design-system`)
  or the designer used a raw value that should become a token. Do not invent a token name, and do not
  quietly inline the literal. This decision belongs to the user.

The rule that makes this stick:

> No literal `Color`, no bare `EdgeInsets` number, no inline `TextStyle` size, no
> `BorderRadius.circular(<number>)` in a design-derived widget. Ever.

## Step 4 — Build it like a Flutter engineer

- Compose small widgets; don't build one 300-line `build` method.
- `const` wherever possible — it is the cheapest rebuild optimisation that exists.
- **Directional** insets and alignment (`EdgeInsetsDirectional`, `start`/`end`), never `left`/`right`,
  so RTL works without a second implementation.
- Semantics on every interactive element (`identifier:` + `label:`). This is what makes Gate 1's
  `labeledTapTargetGuideline` pass and what makes the widget reachable from Maestro in Gate 3.
- No layout that assumes a fixed text height — text scales to 2.0 and the design didn't account for it.
- Take the widget's data as parameters. A component that reaches into a provider isn't a component.

## Step 5 — Catalogue it (Gate 1)

Via `flutteryard:widgetbook`. Non-negotiable:

- A story co-located with the widget.
- Scenarios for every design state **plus** longest-realistic-text, empty, loading/error.
- Modes: light/dark, every locale in `i18n.locales` (**RTL if it ships Arabic/Hebrew**), each breakpoint, text scale 2.0.
- **`designLink` set to the Figma node URL** — this is what makes step 6 repeatable later.

## Step 6 — Verify against the design (Gate 2)

```bash
flutter test        # goldens + meetsGuideline matchers
```

Then compare the rendered scenario to the Figma `get_screenshot`, deliberately:

| Check | Common failure |
|---|---|
| Spacing rhythm | Design uses a 4pt scale; implementation has a stray 13 |
| Corner radii | Radius token vs eyeballed value |
| Type ramp | Right size, wrong weight or line-height |
| Icon size + optical alignment | Icon boxed differently than in the design |
| State colours | Hover/pressed/disabled invented rather than taken from tokens |
| Text overflow | Design shows short text; real content wraps to 3 lines |

If Widgetbook Cloud is configured, push the build and use its Figma diff — that is also where the
human reviewer signs off.

Then prove the rule mechanically:

```bash
grep -nE "Color\(0x|Colors\.[a-z]|fontSize: *[0-9]|BorderRadius\.circular\([0-9]" <the new files>
```

Any hit is a defect to fix before reporting done.

## Step 7 — Report and iterate

```
Widget:   QuantityStepper           lib/design_system/inputs/quantity_stepper.dart
Figma:    node 412:88               designLink set on all 6 scenarios
Tokens:   9 mapped, 0 hardcoded
Gate 1    PASS   18 goldens (3 states × 2 themes × 3 viewports), 4 a11y matchers
Gate 2    PASS   matches node 412:88; RTL verified
Gate 3    N/A    no motion in this component

⚠ Design uses #F4F4F5 for the disabled track; no token exists for it. Used
  colors.surfaceDisabled (#F4F4F6) — 1-unit delta. Confirm, or add the token?
```

Always surface the judgement calls you made. The user can accept a 1-unit delta; they cannot accept
one they were never told about.

## If the design has motion

Hand off to `flutteryard:motion-from-video`. `get_motion_context` gives the keyframes and easing
curves from Figma — which is better input than a video. Gate 3 still applies: it must be verified
running on a device.
