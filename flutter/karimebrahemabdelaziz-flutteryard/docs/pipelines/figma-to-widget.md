# Pipeline: Figma → verified widget

> How `figma-to-widget` actually runs — every file it reads, every hook that fires underneath it,
> every gate that has to settle, and what you see while it happens.
>
> [`docs/how-it-works.md`](../how-it-works.md) has the one-screen sequence diagram. This is the
> annotated version: the same flow with the machinery showing.

**The worked example throughout:** building a `QuantityStepper` from Figma node `412:88`.

---

## 1. The one-screen map

```mermaid
flowchart TB
  subgraph pre["Preflight — checked, never assumed"]
    P1["profile.md exists"] --> P2["design-system.md &lt; 14 days"] --> P3["Figma MCP connected"]
  end

  pre --> S1

  subgraph skill["figma-to-widget · 7 steps"]
    S1["1 · read the existing catalogue"]
    S2["2 · extract the node"]
    S3["3 · map every value to a token"]
    S4["4 · build it"]
    S5["5 · catalogue it"]
    S6["6 · verify against the design"]
    S7["7 · report + iterate"]
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7
  end

  subgraph hooks["Hooks — fire on their own, no prompting"]
    H1["PreToolUse<br/>block-generated-edit"]
    H2["PostToolUse<br/>dart-format-analyze<br/>widget-structure<br/>require-story-for-widget"]
    H3["Stop<br/>stop-gate<br/>widget-gate"]
  end

  S4 -.every write.-> H1
  S4 -.every write.-> H2
  S5 -.every write.-> H2
  S7 -.tries to finish.-> H3

  H2 -.blocks.-> S4
  H3 -.refuses.-> S5

  S6 --> G["Gate 0 · Gate 1 · Gate 2"]
```

The skill drives the *intent*. The hooks enforce the *floor* — they run whether or not the skill is
loaded, whether or not the agent remembers the rules, and they cannot be talked out of it.

---

## 2. The cast

Nine things participate. Knowing who owns what is most of understanding the flow.

| # | Part | Kind | Owns |
|---|---|---|---|
| 1 | [`.flutteryard/profile.md`](onboard.md) | state | Your project's real conventions — Flutter version, state management, `i18n.locales`, breakpoints, Widgetbook version, `deviations:` |
| 2 | `.flutteryard/design-system.md` | state | The token map: every Figma variable → the exact Dart accessor expression. Written by `design-system`, read by everything |
| 3 | `figma-to-widget` | skill | The 7-step loop. The spine of this pipeline |
| 4 | `design-system` | skill | Refreshes #2 from Figma. Called first when the map is stale |
| 5 | `widgetbook` | skill | Owns Gate 1's catalogue entry — the v3/v4 API split |
| 6 | `golden-tests` | skill | Owns the golden mechanics when Gate 1 needs them |
| 7 | `flutter-ui-engineer` | agent | The builder, when the work is delegated. Same standard, and explicitly **cannot review its own work** |
| 8 | 6 hooks | shell | The deterministic floor. Details in §4 |
| 9 | `check_widgets.dart` | script | The actual verifier behind the two widget hooks. Pure `dart:io`, no dependencies |

Note that **#3–#7 are prose** — instructions an agent reads and can, in principle, drift from.
**#8 and #9 are code.** That split is the whole design: opinions live in prose, enforcement lives in
shell and Dart.

---

## 3. Preflight

`figma-to-widget` refuses to guess. Three checks, in order:

| Check | If missing |
|---|---|
| `.flutteryard/profile.md` exists | run `flutteryard:onboard` |
| `.flutteryard/design-system.md` fresher than 14 days | run `flutteryard:design-system` |
| Figma MCP connected | **stop and ask** |

That third one is a deliberate refusal, and the skill says why:

> Building a design from a description of a screenshot is guesswork; say that plainly rather than
> producing a plausible-looking approximation.

**Already running before you typed anything:** `session-profile-check.sh` fired at `SessionStart`,
loaded the profile, and warned if your Flutter version drifted from what the profile records or if
the token map is stale. So the staleness check usually has its answer before step 1.

---

## 4. Every automatic thing that fires

These are not steps the agent chooses. They are bound to lifecycle events in `hooks/hooks.json`
(Claude Code) and `cursor/hooks.template.json` (Cursor) — one set of scripts, both harnesses.

| Hook | Fires on | During this pipeline it… | Blocks? |
|---|---|---|---|
| `session-profile-check` | `SessionStart` | Loads the profile; warns on Flutter drift and stale tokens | no |
| `block-generated-edit` | `PreToolUse(Write\|Edit)` | Stops a hand-edit to any generated file — `*.g.dart`, `*.freezed.dart`, `*.mocks.dart`, `*.gr.dart`, `*.config.dart`, `*.gen.dart` — and points at the annotation to change instead | **yes, both** |
| `dart-format-analyze` | `PostToolUse(Write\|Edit)` | Formats the file you just wrote, then analyzes **just that file**, and feeds real analyzer errors straight back | **yes** on Claude Code; injects on Cursor |
| `widget-structure` | `PostToolUse(Write\|Edit)` | Runs `check_widgets.dart` on the file: one widget per file, no `Widget _buildX()` | **yes** on Claude Code; injects on Cursor |
| `require-story-for-widget` | `PostToolUse(Write\|Edit)` | Notices a new widget with no story and says so | no — advisory by design |
| `observe-command` | `PostToolUse(Bash)` | Watches what actually ran. `flutter test` → a Gate 1 result; `ffmpeg` → Gate 3 | never |
| `stop-gate` | `Stop` | Refuses the finish if the analyzer is red on files you changed | **yes** |
| `widget-gate` | `Stop` | Refuses the finish if a widget you touched lacks a story, a golden, or a locale | **yes** |

### Why the story check is advisory but the gate is not

`require-story-for-widget` fires the instant you write a widget — at which point the story
legitimately doesn't exist yet. It cannot know the story is coming in the next tool call. Blocking
there would deadlock the agent on its own first write.

So the *advisory* fires early to stop "I'll add it later", and `widget-gate` — running at `Stop`,
when all the artifacts either exist or don't — is what actually refuses. Its header says it plainly:

> Blocking a widget's first write on a missing golden would deadlock the agent; refusing the FINISH
> does not.

Same rule, two moments, two strengths.

---

## 5. The seven steps, annotated

### Step 1 — Read the catalogue *before* generating anything

```bash
find . -name "*.stories.dart" -not -path "*/build/*"     # Widgetbook v4
grep -rl "@UseCase(" --include=*.dart . | head -30       # Widgetbook v3
```

Plus `get_code_connect_map` — if the Figma node is already mapped to a code component, **that
mapping is authoritative** and you use the mapped component instead of building a second one.

> This is the step agents skip, and skipping it is why generated UI looks foreign in an existing app.

Half of "build this component" is already solved by something in the catalogue with different
arguments. A duplicate button is a net negative.

### Step 2 — Extract the node

Six Figma MCP tools, each with a distinct job:

| Tool | Gives you | Used for |
|---|---|---|
| `get_screenshot` | PNG of the node | **The visual reference.** Get it first and actually look at it |
| `get_variable_defs` | Colours, spacing, type, radii | The input to step 3 |
| `get_metadata` | Layer ids, names, types, positions | Structure and hierarchy |
| `get_design_context` | Generated code | **Read for structure and measurements — never paste** |
| `download_assets` | Icons/images | Real assets, not approximations |
| `get_motion_context` | Keyframes, easing | If it animates → hand off (see §9) |

The trap is `get_design_context`. It returns **React/Tailwind-shaped output** — a description of
structure and measurement, not Flutter. Transliterating it produces `Container`-nested soup that no
Flutter engineer would write, and the linter will flag it.

### Step 3 — Map every value to a token

For each value from `get_variable_defs`, find its Dart accessor in `.flutteryard/design-system.md`.

- **Found** → use the accessor.
- **Not found** → **stop and ask.** Either the map is stale, or the designer used a raw value that
  should become a token. Do not invent a token name. Do not quietly inline the literal.
  *That decision belongs to you, not the agent.*

The rule that makes it stick:

> No literal `Color`, no bare `EdgeInsets` number, no inline `TextStyle` size, no
> `BorderRadius.circular(<number>)` in a design-derived widget. Ever.

Because a widget built from literals looks correct exactly once — until a token changes and it
silently stops matching the design system.

### Step 4 — Build it

Six rules, each with a reason that isn't taste:

| Rule | Why |
|---|---|
| Compose small widgets | Not one 300-line `build` |
| `const` wherever possible | The cheapest rebuild optimisation that exists |
| `EdgeInsetsDirectional`, `start`/`end` | RTL works without a second implementation |
| Semantics `identifier:` + `label:` | Accessibility, **and** Gate 1's `labeledTapTargetGuideline`, **and** how Maestro finds it later |
| No fixed text height | Text scales to 2.0; the design didn't account for it |
| Data comes in as parameters | A component that reaches into a provider isn't a component |

**This is where the write loop gets loud.** Every single `Write`/`Edit` triggers:

```
   your write
       │
       ├─ PreToolUse   block-generated-edit    ← refuses generated files (*.g.dart, *.freezed.dart, …)
       │
       └─ PostToolUse  dart-format-analyze     ← formats, then analyzes THIS file
                       widget-structure        ← one widget/file, no Widget _buildX()
                       require-story-for-widget ← "no story yet" (advisory)
```

If `dart analyze` finds an error, you don't continue — the hook hands the analyzer's real output
back and says *"Do not proceed to tests or to the next file until this analyzes clean."* That single
hook is described in its own header as the highest-value one in the kit, because it converts
"the model thinks this compiles" into "the analyzer says this compiles", on every edit.

If you write a second widget into the file, or a `Widget _buildRow()` helper, `widget-structure`
blocks with the reason — both are rebuild-cost rules, not style preferences: *a widget-returning
method can never be `const` and rebuilds with its parent.*

### Step 5 — Catalogue it → **Gate 1**

Delegated to the `widgetbook` skill, which knows your project's v3/v4 API. Non-negotiable:

- A story **co-located** with the widget.
- Scenarios for every design state **plus** the three that break layouts: longest realistic text,
  empty/null, loading/error.
- Modes: light/dark × every locale in `i18n.locales` (**RTL if the app ships Arabic or Hebrew**) ×
  each breakpoint × text scale 2.0.
- **`designLink` set to the Figma node URL** — this is what makes step 6 repeatable months later.

`.stories.dart` files are exempt from `widget-structure`, so writing the story doesn't trip the
one-widget rule.

### Step 6 — Verify → **Gate 1 + Gate 2**

```bash
flutter test        # goldens + meetsGuideline matchers
```

`observe-command` sees that command actually run and records it as an **observed** Gate 1 result —
as opposed to one the skill merely claimed. The viewer shows the difference (§7).

Then the deliberate comparison against `get_screenshot`:

| Check | The common failure |
|---|---|
| Spacing rhythm | Design uses a 4pt scale; implementation has a stray 13 |
| Corner radii | Radius token vs eyeballed value |
| Type ramp | Right size, wrong weight or line-height |
| Icon size + optical alignment | Icon boxed differently than in the design |
| State colours | Hover/pressed/disabled invented rather than taken from tokens |
| Text overflow | Design shows short text; real content wraps to 3 lines |

And then the rule from step 3 is proven **mechanically**, not asserted:

```bash
grep -nE "Color\(0x|Colors\.[a-z]|fontSize: *[0-9]|BorderRadius\.circular\([0-9]" <the new files>
```

Any hit is a defect to fix before reporting done. This is the pattern the whole kit runs on: the
opinion in step 3 is only real because a command in step 6 can catch it.

### Step 7 — Report and iterate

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

That last block is the point of the whole report:

> The user can accept a 1-unit delta; they cannot accept one they were never told about.

---

## 6. The three gates that apply

From [`shared/verification-gates.md`](../../shared/verification-gates.md). This pipeline settles
0, 1 and 2. Gates 3–5 are other pipelines'.

| Gate | Name | Passes when | Enforced by |
|---|---|---|---|
| **0** | Static | `dart analyze` clean on changed files | `dart-format-analyze` per write · `stop-gate` at finish |
| **1** | Widgetbook | Story + scenarios + modes + `designLink` + goldens + 4 `meetsGuideline` matchers + one-widget-per-file | `widget-structure` per write · `widget-gate` at finish |
| **2** | Figma parity | No unexplained visual delta, **zero hardcoded design values** | Judgement + the `grep`. Reported via `fy-event` |

The four accessibility matchers Gate 1 requires:

```dart
await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
await expectLater(tester, meetsGuideline(textContrastGuideline));
await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
```

Note that Gate 2 has **no hook**. Nothing can mechanically decide "this matches the design" — so it
is settled by judgement and reported explicitly. That asymmetry is honest rather than papered over:
a gate with a verifier is enforced by the verifier; a gate without one is enforced by having to say
so out loud.

### Golden discipline

`--update-goldens` is a **decision, never a reflex.** When a golden fails the default assumption is
that *the code* is wrong. Only after reading the diff and stating why the new rendering is correct
may goldens be regenerated — and the reason goes in the PR description.

---

## 7. The two ways this stops you

### A blocked write (mid-flow, Gate 0 or the structure rules)

```
you write quantity_stepper.dart
  → dart-format-analyze:  error - The method 'Text' isn't defined …
  → BLOCKED. Analyzer output handed back. Fix, rewrite, hook re-runs.
```

Cheap, immediate, and scoped to the one file you touched.

### A refused finish (Gate 1, at `Stop`)

```
you try to finish
  → widget-gate:  QuantityStepper — [missing-golden], [locale-coverage: ar]
  → REFUSED. "Do not finish here." + what's missing.
```

Three properties worth knowing:

1. **Only files this task touched.** It reads `git status --porcelain`, so a brownfield repo full of
   pre-existing violations stays usable. A gate that lights up on everything gets disabled in a week.
2. **It won't trap you.** It stamps a checksum of its own complaint. If the *identical* gap comes
   back a second time, it says so once more and then **lets you stop** — while stating clearly that
   Gate 1 has not passed and the task should not be reported as done.
3. **A verifier crash never blocks.** Only a clean `exit 1` — "I found violations" — stops anything.
   Any other exit code is the checker failing, and it gets out of your way.

### When a gate genuinely can't run

Report it **SKIPPED with the reason**. Not omitted.

> A skipped gate is an honest result. A silently omitted gate is a lie about the state of the code.

---

## 8. What you see while it runs

Every hook writes one JSON line to `.flutteryard/run/events.jsonl`. The viewer renders that stream:

```bash
tools/fy-viewer.sh ~/code/your-app          # → http://localhost:4321
```

During this pipeline you'd see, roughly in order:

| Event | Emitted by |
|---|---|
| `skill` `figma-to-widget` | the skill, via `fy-event` |
| `file.write` `path=lib/design_system/inputs/quantity_stepper.dart` | `dart-format-analyze` |
| `check` `name=analyze status=fail gate=0 blocking=true` | `dart-format-analyze` |
| `check` `name=widget-structure status=pass gate=0` | `widget-structure` |
| `note` `hook=require-story-for-widget gate=1` | `require-story-for-widget` |
| `check` observed from a real `flutter test` | `observe-command` |
| `gate` `gate=1 status=pass` | `widget-gate` |
| `gate` `gate=2 status=pass` | the skill, via `fy-event` |

The distinction the viewer draws — **observed vs reported** — is exactly the one this kit exists for:
a gate settled by a command that genuinely ran, versus one a skill claimed.

Hooks can see writes, analyzer results, blocks and commands. They cannot see *intent*. So a skill
reports the rest itself:

```bash
tools/fy-event.sh skill figma-to-widget
tools/fy-event.sh step  "mapping 9 tokens to Dart accessors"
tools/fy-event.sh gate  2 pass "matches node 412:88, 0 hardcoded"
```

`FY_TELEMETRY=0` turns the whole stream off. The gates work identically without it.

---

## 9. Where this pipeline hands off

| Situation | Goes to | Why |
|---|---|---|
| The design is a whole frame, not one component | `figma-to-screen` | Decompose first, reuse the catalogue, build only what's missing |
| The node animates | [`motion-from-video`](motion-from-video.md) | `get_motion_context` gives real keyframes — better input than a video. **Gate 3 then applies:** it must run on a device, and *you* give the verdict |
| Token map was stale | `design-system` | Refresh before building, never after |
| The story API is unfamiliar | `widgetbook` | Owns the v3/v4 split |
| Goldens need setting up | `golden-tests` | Owns the mechanics |
| The widget is built | [`code-review`](feature.md#7-the-boundary-that-is-actually-enforced) | The builder **cannot review its own work** — and the reviewer has no write tools at all |

---

## 10. The one-paragraph version

You give it a Figma node. It checks that it knows your project and your tokens, and refuses to
proceed on guesswork if it doesn't. It reads what you've already built before generating anything.
It pulls the node, maps every single value to a real token accessor — asking you rather than
inventing when one is missing — and writes idiomatic Flutter. While it writes, hooks format,
analyze, and structurally check every file, blocking on real errors. It catalogues the widget with
every state, theme, locale and breakpoint, runs goldens and accessibility matchers, compares the
result against the design, and proves the no-hardcoded-values rule with a `grep` instead of a
promise. When it tries to finish, a gate checks that the widgets it touched really do have stories,
goldens, and every locale — and refuses if not. Then it reports the gates with real command output
and every judgement call it made.

**A claim is not a result.**
