# Pipeline: idea → vertical feature slice

> How `feature` actually runs — the widest flow in the kit, where four agents, five skills and two
> independent verifiers compose. This is the pipeline where the **agent boundaries** stop being
> advice and start being enforced by capability.
>
> Third in the series, after [`figma-to-widget.md`](figma-to-widget.md) (machinery decides) and
> [`motion-from-video.md`](motion-from-video.md) (you decide). This one is about **who** decides.

**The worked example throughout:** adding an `order_tracking` feature to an app that already has seven.

---

## 1. What makes this one different

The other two pipelines are one skill doing one job. `feature` is a **conductor** — it barely
implements anything itself. It reads the project, delegates shape to `architecture`, state to
`state-management`, catalogue to `widgetbook`, coverage to `test-strategy`, and then hands the whole
thing to an agent that is **structurally incapable of approving it**.

```mermaid
flowchart TB
  F["<b>feature</b><br/><i>the conductor</i>"]

  A["architecture<br/><i>shape + boundaries</i>"]
  S["state-management<br/><i>the invariants</i>"]
  W["widgetbook<br/><i>Gate 1</i>"]
  T["test-strategy<br/><i>Gate 4</i>"]

  F --> A & S & W & T

  A --> V1["check_layers.dart"]
  W --> V2["check_widgets.dart"]

  V1 & V2 --> BUILD["scaffold compiles,<br/>tests pass, stories render"]

  BUILD --> R["<b>code-review</b><br/>flutter-reviewer"]
  R --> done(["Merge"])

  classDef ro stroke-width:3px
  class R ro
```

And the second difference: this pipeline's gate fires **before the feature does anything.**

> The gate: the scaffold analyzes clean, its test passes, and its stories render — **immediately,
> before any real logic is written.**
>
> A scaffold that needs fixing before it runs isn't a scaffold.

---

## 2. The cast

Bigger than the other two, because that's the point.

| # | Part | Kind | Owns |
|---|---|---|---|
| 1 | [`.flutteryard/profile.md`](onboard.md) | state | `structure`, `state`, `di`, `melos`, `codegen`, `mocks` — every branch below reads it |
| 2 | **An existing feature in your repo** | state | The actual template. See §3 |
| 3 | `feature` | skill | The conductor. Shape, order of construction, the scaffold gate |
| 4 | `architecture` | skill | Layer boundaries and dependency direction |
| 5 | `state-management` | skill | The five invariants that outlive any library choice |
| 6 | `widgetbook` · `test-strategy` | skills | Gate 1 and Gate 4 |
| 7 | `code-review` | skill | The independent pass |
| 8 | `check_layers.dart` | verifier | 4 boundary rules. **Not hook-driven** — see §6 |
| 9 | `check_widgets.dart` | verifier | Widget structure + catalogue. **Hook-driven** |
| 10 | `flutter-architect` | agent | Boundaries. *Cannot review its own work* |
| 11 | `flutter-engineer` | agent | The build. *Cannot review its own work* |
| 12 | `flutter-test-engineer` | agent | Coverage at the cheapest level |
| 13 | `flutter-reviewer` | agent | **No write tools. By design.** See §7 |

---

## 3. "Copy the project, not the template"

Before writing anything, the skill reads **an existing feature in your repo, end to end** — file
naming, folder layout, barrels, error handling, DI registration, test style.

> A structurally "better" slice that looks foreign next to the other seven is worse than a consistent
> one. If you think the existing convention is wrong, say so once — then follow it.

This is the same instinct as `figma-to-widget` step 1 (read the catalogue before generating), applied
one level up. And it's why `architecture` opens with a matching prohibition:

> **Do not propose migrating a working architecture.** A feature-first Bloc app is not improved by
> being told it should be Riverpod.

`state-management` says the same thing a third time: read `state:` in the profile and **use what the
project uses** — the invariants matter far more than the library.

Three skills, one rule: *the project outranks the opinion.* If `structure: mixed`, **that** is a real
finding — surface it, propose a direction, let the user choose.

---

## 4. The shape, and permission to skip it

```
lib/features/order_tracking/
├── data/            DTOs (+ codegen) · remote source · repository impl
├── domain/          entities · repository interface · use-cases
└── presentation/    screen · widgets/ · widgets/*.stories.dart · controller
test/features/order_tracking/…      mirrors lib exactly
```

Immediately followed by the instruction people skip:

> **Skip the layers that don't earn their place.** A settings toggle does not need a use-case class,
> a DTO, and a repository interface. Ceremony that exists only to match a diagram is cost with no
> benefit — scale the structure to the feature.

The build order is not arbitrary — it follows the dependency direction, so nothing is ever written
against something that doesn't exist yet:

| # | Layer | Constraint |
|---|---|---|
| 2 | **domain** first | Entities + repository interface. **Pure Dart, no Flutter import** |
| 3 | data | DTOs with codegen. **Map DTO → entity at the boundary** so transport shapes never leak inward |
| 4 | presentation | Controller/bloc per the profile, then screen and widgets |
| 5 | wiring | Routing and DI *the way the project already does it* |
| 6 | stories | Every widget, real states — **not `Default` only** |
| 7 | tests | Domain unit · controller · widget |
| 8 | codegen | `dart run build_runner build --delete-conflicting-outputs` |

---

## 5. The one rule everything else serves

```
presentation ──▶ domain ◀── data
                   ▲
     (domain depends on nothing)
```

- `domain` imports no Flutter, no Dio, no Isar. **Pure Dart.** That's what makes it testable in
  milliseconds and what stops a UI change breaking business rules.
- `data` implements interfaces `domain` declares.
- **Features do not import each other's internals.** Cross-feature needs go through `core`, a shared
  domain interface, or an explicit public barrel — never `../../other_feature/data/`.

`check_layers.dart` turns each clause into a named, reproducible violation:

| Rule | Fails on |
|---|---|
| `domain-purity` | `domain/` importing `package:flutter`, or Dio/http/Isar/Drift/Hive/Firebase/Riverpod/Bloc/… |
| `dependency-direction` | `domain/` or `data/` importing `presentation/` |
| `feature-encapsulation` | One feature reaching into another's `data/` or `presentation/` |
| `relative-import` | A deep relative import (`../../`) that hides the boundary being crossed |

The script's own header states its limits, which is why it's trustworthy:

> Deliberately conservative: it reports what it can prove from import paths. **It is a boundary
> tripwire, not a full architecture analysis.**

And the reason to wire it into CI is one sentence:

> A boundary checked only during review is a boundary that erodes.

---

## 6. Why one verifier has hooks and the other doesn't

This is the structural insight of this pipeline, and it's invisible unless you compare the two.

|  | `check_widgets.dart` | `check_layers.dart` |
|---|---|---|
| Run by | `widget-structure` (per write) + `widget-gate` (at Stop) | **No hook.** Invoked by skills and agents |
| Because | One widget per file is a property **of one file** | A layering violation is a property **of the graph** |
| `observe-command` records it as | Gate 0 / Gate 1 | `GATE=""` — *"layer check"*, **no gate number** |

A single-file rule can be checked the instant that file is written. A boundary rule cannot: a vertical
slice is inherently multi-file, and `domain/order.dart` importing `package:flutter` is only a
violation *relative to a structure that doesn't fully exist yet* mid-scaffold. Blocking on it per
write would fire constantly on half-built slices.

So layering is checked **at the end of the scaffold**, by the skill, and again independently by the
reviewer. `observe-command` deliberately assigns it no gate number — it records that the layer check
genuinely ran, without claiming it settled a numbered gate.

Meanwhile the hooks are still fully active throughout: `dart-format-analyze` on every write,
`widget-structure` on every widget, `stop-gate` and `widget-gate` refusing the finish. Gate 0 and
Gate 1 are enforced continuously; layering is enforced deliberately.

---

## 7. The boundary that is actually enforced

Every build agent's file says the same sentence — `flutter-architect`, `flutter-engineer`,
`flutter-ui-engineer`, `flutter-motion-engineer`:

> **You cannot review your own work.**

In most toolkits that would be a hopeful comment. Here it is a **capability**:

```yaml
# agents/flutter-reviewer.md
tools: Bash, Read, Grep, Glob      # ← no Edit. no Write.
readonly: true                     # ← Cursor's equivalent
```

The agent's own file explains why both lines exist:

> You cannot edit. You report. **Findings and edits in one pass are unreviewable.**
>
> This is enforced by capability in both harnesses, not left to discipline: Claude Code withholds
> `Edit`/`Write` via the `tools:` list; Cursor withholds them via `readonly: true`.

That is the same prose-vs-code split as the hooks, applied to agents: the *instruction* not to
self-review is prose, but the *inability* to edit while reviewing is configuration the harness
enforces. And it survives the Cursor install, because skills and agents are copied byte-identical —
CI asserts exactly that.

### What the reviewer is actually for

Its hard rule:

> **Every finding cites `file:line` and names the command, test, or measurement that demonstrates it.**
> If you cannot produce that reproduction, you have a suspicion, not a finding.

With the reasoning that makes it a discipline rather than a slogan:

> A review with three real findings beats one with three real and seven speculative — the speculative
> ones cost the author more time than the review saved, and after a few of them nobody reads you.

It runs the tools **first** (`dart analyze`, `dart format`, `flutter test`, `check_layers.dart`) —
they hand it the reproductions for free — and then looks hardest at what tools can't see:

| Verification gap | Why it matters |
|---|---|
| New widget, no story | Gate 1 not met — the states have no coverage |
| New animation, no Maestro run | Gate 3 not met; a golden did not verify that motion |
| **Goldens regenerated with no stated reason** | **Always call this out.** It's how a test suite quietly becomes a rubber stamp |
| Bug fixed with no regression test | The fix isn't permanent |
| A gate reported passing with no findable evidence | The claim outran the result |

And, importantly:

> **Say when the diff is fine.** Manufacturing findings to look thorough is the fastest way to make
> review worthless.

---

## 8. State: the five invariants

`state-management` defers the library to the profile and then holds five things constant:

| # | Invariant | The bug it prevents |
|---|---|---|
| 1 | **Model async state as one type, never three fields** | `isLoading: true` alongside a non-null `error`. *Every "spinner stuck forever" bug traces back to this* |
| 2 | Rebuild the smallest subtree that changed | `ref.watch(p.select(…))` / `BlocSelector`; never one consumer around a whole screen |
| 3 | UI holds no business logic | A widget computing a discount has taken work that belongs in domain, where it tests in milliseconds |
| 4 | Dispose everything | Controllers, subscriptions, timers, focus nodes |
| 5 | State is testable without a widget | *If testing a state change requires pumping a widget, the logic is in the wrong place* |

Invariant 2 has a verifier, which is what makes it a rule rather than a preference:

```dart
var buildCount = 0;
// pump, change an unrelated field, pump again
expect(buildCount, 1);   // the widget must NOT have rebuilt
```

> That test is the difference between "I used select" and "select is actually working."

---

## 9. Testing at the cheapest level that catches it

> A 90%-covered app whose checkout logic is only exercised through widget tests is worse tested than
> a 60%-covered one with the money paths unit-tested.

| Level | Speed | Test here when | Don't |
|---|---|---|---|
| **Unit** (pure Dart) | ms | Business rules, mapping, validation, state transitions | — |
| **Widget** | ~100 ms | A widget renders from inputs; taps fire callbacks | Re-test domain rules through the UI |
| **Golden** | ~100 ms | Visual appearance across states and modes | Test behaviour with a picture |
| **Integration** | seconds | The wiring is right end to end | Cover every branch here |
| **Maestro** (device) | seconds | Motion, gestures, real-device behaviour | Use for logic |

This table is why `domain` being pure Dart in §5 pays off: business rules land in the millisecond row
instead of the hundred-millisecond one.

---

## 10. The gates

```bash
dart analyze                                                    # Gate 0
dart run …/skills/architecture/scripts/check_layers.dart lib    # layering
flutter test                                                    # Gates 1 + 4
```

| Gate | Settled by |
|---|---|
| **0** Static | `dart-format-analyze` per write · `stop-gate` at finish |
| **1** Widgetbook | `widget-structure` per write · `widget-gate` at finish · `flutter test` goldens + a11y |
| **4** Behaviour | `flutter test`, green, coverage on changed files not dropping |
| *(layering)* | `check_layers.dart` — a verifier without a gate number, run deliberately |
| **3** Maestro | Only if the feature has motion or spans screens → [`motion-from-video`](motion-from-video.md) |

All green **on the scaffold itself**, before feature logic goes in:

```
Feature: order_tracking       12 files, mirroring features/checkout
Gate 0  PASS  analyze clean
Layers  PASS  0 violations
Gate 1  PASS  3 widgets, 9 scenarios, 18 goldens, a11y matchers pass
Gate 4  PASS  7 tests (4 domain, 2 controller, 1 widget)

Stubbed for you to fill in: OrderTrackingRemoteSource.fetch() returns a fixture.
```

That last line is the honest part. The scaffold is *complete and verified*, and it is also *not the
feature*. Saying which is which is the deliverable.

---

## 11. The handoff chain

Where this pipeline differs most from the other two: it ends by **handing off to someone else.**

| Stage | Agent | Then |
|---|---|---|
| Shape and boundaries | `flutter-architect` | Cannot review its own work |
| Build the slice | `flutter-engineer` | Cannot review its own work |
| A widget comes from Figma | → `flutter-ui-engineer` | [`figma-to-widget`](figma-to-widget.md) |
| Anything animates | → `flutter-motion-engineer` | [`motion-from-video`](motion-from-video.md) — needs device verification the engineer doesn't do |
| Coverage | `flutter-test-engineer` | Cheapest level that catches it |
| **Review** | **`flutter-reviewer`** | **Read-only by capability. Declines if it authored the code this session** |

Every arrow exists because the previous agent's file *forbids* it from continuing. Motion goes to the
motion engineer not as routing preference but because the engineer's boundaries say so. The reviewer
declines work it authored — *"If you authored the code in this session, you are not independent. Say
so and decline."*

---

## 12. The one-paragraph version

You ask for a feature. It reads your profile and then reads an **existing feature in your repo**,
because a structurally better slice that looks foreign is worse than a consistent one. It scaffolds
domain first — pure Dart, no Flutter — then data mapping DTOs to entities at the boundary, then
presentation, wiring routing and DI the way you already do it, skipping any layer that doesn't earn
its place. While it writes, hooks format and analyze every file and enforce one-widget-per-file. Then
it runs two independent verifiers — `check_widgets.dart` for the catalogue, `check_layers.dart` for
the four boundary rules — plus `flutter test` for goldens, a11y and behaviour, **and it does all of
this on the empty scaffold, before any real logic exists**, because a scaffold that needs fixing
before it runs isn't a scaffold. It reports which parts are stubbed. Then it hands the whole thing to
a reviewer that has no write tools, cites `file:line` and a reproduction for every finding, drops
anything it can't reproduce, looks hardest at the gates nobody ran — and declines outright if it
wrote the code itself.

**A claim is not a result — and the author is never the one who gets to decide.**
