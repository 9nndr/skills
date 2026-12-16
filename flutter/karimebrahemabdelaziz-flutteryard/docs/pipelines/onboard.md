# Pipeline: repo → project profile

> How `onboard` actually runs — the skill the other three depend on, the one whose gate is
> **determinism**, and the one field that can silently break Gate 1 in either direction.
>
> Fourth in the series. [`figma-to-widget`](figma-to-widget.md), [`motion-from-video`](motion-from-video.md)
> and [`feature`](feature.md) all open by reading `.flutteryard/profile.md`. **This is where it comes
> from** — and what happens when it's wrong.

---

## 1. Why this runs first

Every other skill in the kit reads one file. This skill writes it.

```mermaid
flowchart TB
  repo["Your repo<br/><i>pubspec · lib/ · l10n · .maestro</i>"]
  ob["<b>onboard</b><br/>detect, don't assume"]
  prof[".flutteryard/profile.md"]

  repo --> ob --> prof

  prof --> arch["architecture<br/><i>structure · melos</i>"]
  prof --> sm["state-management<br/><i>state · codegen</i>"]
  prof --> ds["design-system<br/><i>tokens_path · figma_file</i>"]
  prof --> wb["widgetbook<br/><i>version 3 vs 4</i>"]
  prof --> mo["maestro<br/><i>present · mcp · example_app</i>"]
  prof --> gate["<b>widget-gate</b><br/><i>i18n.locales → Gate 1</i>"]
  prof --> hook["session-profile-check<br/><i>every session start</i>"]

  classDef k stroke-width:3px
  class prof k
```

The stated purpose is not documentation:

> The point is not documentation. It is **preventing the kit from imposing its opinions on a codebase
> that already made different, legitimate choices.** A Bloc project gets Bloc advice because this file
> says `state: bloc`.

That single sentence is what lets one set of skills be opinionated for greenfield work and respectful
of brownfield code. Without the profile, "opinionated" would just mean "wrong about your repo."

---

## 2. The rule that governs the whole skill

> **Detect, don't assume.** Run these and read the output. **Do not infer a field you did not observe.**

Which is why `unknown` and `mixed` are first-class values, not failure states:

> **`unknown` / `mixed` is a real answer.** Do not guess a value to fill the field. `mixed` means the
> codebase disagrees with itself — say so and ask before imposing one side.

`structure: mixed` is *a finding, not a failure.* The skill surfaces it and lets you choose a
direction. Compare with the alternative: a profile that confidently says `feature-first` about a repo
that's half layer-first, quietly steering every later skill wrong.

---

## 3. What it actually looks at

Six detection passes, each reading real output rather than a convention:

| # | Looks at | Produces |
|---|---|---|
| 1 | `flutter --version` (or `fvm`), `pubspec.yaml`, `ls -a` | `flutter`, `dart`, `min_sdk`, `melos`, `lints` |
| 1 | Dependency → field mapping (below) | `state`, `routing`, `di`, `codegen`, `widgetbook.*`, `test.*` |
| 1 | `l10n.yaml`, `*.arb`, `supportedLocales` | **`i18n.locales`, `i18n.rtl`** — see §4 |
| 2 | `find lib -maxdepth 2 -type d` | `structure` — from **the tree, not the docs** |
| 3 | `dart analyze`, `flutter test` — actually run | `baseline.*` |
| 4 | `ThemeExtension` subclasses, `lib/theme`, `lib/design_system` | `design_system.source`, `tokens_path` |
| 5 | `.maestro/`, MCP reachability, a runnable `example/` | `maestro.present`, `mcp`, `example_app` |

The dependency map is mechanical — no judgement, so no drift between runs:

| In `pubspec.yaml` | Field |
|---|---|
| `flutter_riverpod` / `hooks_riverpod` / `riverpod_annotation` | `state: riverpod` |
| `flutter_bloc` / `bloc` | `state: bloc` |
| `provider` (and no riverpod) | `state: provider` |
| `get` | `state: getx` |
| none of the above | `state: setstate` |
| `widgetbook: ^3` / `widgetbook_annotation` | `widgetbook.version: 3` |
| `widgetbook: ^4` **or** any `*.stories.dart` present | `widgetbook.version: 4` |
| `alchemist` / `golden_toolkit` | `test.golden:` |

**Widgetbook v4 is still prerelease** (`4.0.0-beta.*`); v3 is the stable line. The `widgetbook` skill
branches hard on this field because *the two APIs are unrelated* — so recording what the project
actually has matters more than recording the newer one.

### Step 3 has a stop condition

```bash
dart analyze          # → baseline.analyze
flutter test          # → baseline.tests
```

If either is already failing, **record it and stop to tell the user.**

> Do not begin feature work in a red repo; you will not be able to tell your breakage from the
> pre-existing breakage.

This is the only place in the kit where a skill's job is to *refuse to start*, and the reason is
diagnostic rather than procedural.

---

## 4. `i18n.locales` — the one field that breaks Gate 1 in both directions

Most profile fields steer advice. This one is **wired directly into a verifier.**

`check_widgets.dart` parses it out of the profile with a regex and uses it as the ground truth for
the `locale-coverage` rule — the same rule `widget-gate` runs when you try to finish:

```dart
// check_widgets.dart
if (RegExp(r'^i18n:').hasMatch(line)) …
final m = RegExp(r'^\s*locales:\s*\[(.*)\]').firstMatch(line);
```

So the failure modes are symmetric, and the skill spells both out:

| Getting it wrong | Consequence |
|---|---|
| **Over-broad** — listing a locale the app doesn't ship | Gate 1 fails widgets for a locale that doesn't exist. **False failures** |
| **Under-broad** — missing one it does ship | Widgets never rendered in it. **RTL bugs ship** |
| **Empty** (`locales: []`) | The locale check reports **SKIPPED with a reason** — an honest result |

> `i18n.locales` is **load-bearing, not decorative.**

Derive it from `*.arb` filenames (`app_ar.arb` → `ar`), `l10n.yaml`, or `supportedLocales`. Set
`rtl: true` when any listed locale is RTL (`ar`, `he`, `fa`, `ur`).

This is the tightest coupling in the kit between something a skill *detected* and something a hook
later *enforces* — and it's why "detect, don't assume" is the governing rule rather than a nicety.

---

## 5. Who reads what

The connective tissue for the whole pipeline series. Every field has a consumer; that's why it's in
the schema.

| Field | Read by |
|---|---|
| `flutter` | `session-profile-check` — drift warning at every session start |
| `structure`, `melos` | `architecture`, `feature` |
| `state`, `codegen` | `state-management`, `feature`, `flutter-engineer` |
| **`i18n.locales`, `rtl`** | **`check_widgets.dart` → `widget-gate` → Gate 1** · `figma-to-widget` step 5 · `widgetbook` |
| `widgetbook.version` | `widgetbook` (v3 `@UseCase` vs v4 `*.stories.dart` — unrelated APIs) |
| `design_system.tokens_path`, `figma_file` | `design-system`, `figma-to-widget` prerequisites |
| `design_system.synced` | `session-profile-check` — the 14-day token staleness warning |
| `maestro.present`, `mcp`, `example_app` | `maestro`, `motion-from-video` prerequisites → Gate 3 |
| `test.golden`, `test.mocks` | `test-strategy`, `golden-tests` |
| `baseline.*` | Written here, refreshed by the verification gates |
| `deviations` | **Every skill** — see §6 |
| `lints` | `code-review` |

Note the ownership rule that keeps this from becoming a write-conflict:

> **Write back only your own fields.** `design-system` owns `design_system.synced`; verification gates
> own `baseline`. Do not rewrite the whole file.

---

## 6. `deviations` are the user's words

The profile has one section the kit is forbidden to author freely:

```yaml
deviations:
  - "Uses Bloc, not Riverpod. Migration is out of scope."
  - "Goldens are macOS-generated; CI skips them."
```

Three rules protect it:

1. **Preserve `deviations` and Notes** if the file already exists — *they are the user's words, not
   yours.*
2. **Ask before recording a deviation.** Surface the contradiction once and let the user decide
   whether it's a deviation to respect or a problem to fix. *Don't quietly enshrine a bug as a
   convention.*
3. **Never contradict them.** Surfacing "you could migrate to X" **once** is fine; repeating it is
   nagging.

Rule 2 is the subtle one. A naïve profiler would notice `auth/` uses `setState` while everything else
uses Riverpod and either "fix" it or silently record it as intentional. Both are wrong — one destroys
a choice, the other launders an accident. The skill asks.

---

## 7. The gate is determinism

Every other pipeline's gate is a tool saying the code is correct. This one can't use that — there's
no "correct" profile to compare against. So the gate is **reproducibility**:

> Gate 0 only. Then: **re-running `onboard` must produce the same profile** (modulo `generated:`).
> If a second run disagrees with the first, **a field was guessed rather than detected** — fix it.

That's a genuinely clever verifier for a detection task. A guessed field is unstable by nature: it
comes from inference, and inference varies run to run. A detected field comes from `grep` output and
doesn't. **Running it twice separates the two mechanically** — no judgement required.

It is the same principle as the rest of the kit, turned inward: *a claim is not a result.* "I detected
this" is a claim; "it detects the same thing twice" is a result.

---

## 8. How the profile reaches every session

`onboard` runs once. `session-profile-check.sh` delivers its output on every session start, and it
**never blocks** — orientation isn't enforcement.

**No profile:**

> This is a Dart/Flutter project with no `.flutteryard/profile.md`. Skills need the profile to know
> the project's state management, routing, codegen, Widgetbook version, and design-token location —
> **without it they will guess.** Run the `onboard` skill before doing Flutter work here.

**Profile present**, it does three things:

| | |
|---|---|
| 1 | Prints the whole `yaml` block into context — *"every skill must honour this"* |
| 2 | **Flutter drift** — compares `flutter:` against the installed version. If they differ: *goldens and generated code may be stale; expect golden diffs that are environmental rather than real* |
| 3 | **Token staleness** — if `design_system.synced` is >14 days old, tells you to run `design-system` before building anything from a design |

It also calls `fy_event_session` to open a fresh run for the viewer, keyed on `session_id`
(Claude Code) or `conversation_id` (Cursor) so the id survives a restart of the same conversation.

Check 2 is what makes drift a *warning* rather than a mystery: a golden that fails after an SDK bump
is environmental, and being told so up front saves an hour of chasing a real-looking diff.

> ### ⚠ One documented behaviour that isn't implemented
>
> [`shared/profile.schema.md`](../../shared/profile.schema.md) rule 4 says:
>
> > Treat it as stale after 30 days or an SDK bump. `session-profile-check.sh` warns.
>
> The hook warns on the **SDK bump** and on **14-day token staleness**. It does **not** check the
> profile's own `generated:` date, so the 30-day half of that rule never fires. `skills/onboard/SKILL.md`
> repeats the 30-day trigger under "When this applies".
>
> Either the hook is missing an age check (it already has the exact pattern, used for `synced:`), or
> the docs overstate it. Unresolved as of `v0.1.1`.

---

## 9. The report

```
Flutter 3.35.2 (fvm-pinned) · feature-first · riverpod + go_router · freezed
Widgetbook v3, 41 use-cases, Cloud configured
Design tokens: lib/theme (3 ThemeExtensions) — Figma file not linked yet
Tests: 142 pass, 61% coverage · goldens via alchemist · no integration_test
Maestro: installed, no flows yet
Baseline: analyze clean

⚠ 12 widgets under lib/features/checkout have no use-case — Gate 1 blind spot.
⚠ auth/ uses setState while the rest uses riverpod — mixed. Deviation, or cleanup?
```

Both warnings are the shape the kit cares about. The first names a **blind spot** — not a failure, an
area where a gate currently proves nothing. The second is the §6 question, asked rather than decided.

---

## 10. When *not* to run it

> **Not** for re-running casually. The profile is cheap to read and expensive to churn.

Re-run when: no profile exists · it's >30 days old · Flutter drifted · the project changed something
structural (adopted Widgetbook, switched routers, added melos).

The reason churn is expensive is §6 — every re-run is another chance to lose a `deviation` or a Note,
which is why preservation is rule 1 of step 6 rather than an afterthought.

---

## 11. The one-paragraph version

You run it once, in a repo it's never seen. It reads your actual `flutter --version`, your actual
`pubspec.yaml`, your actual directory tree, your actual `.arb` files — and refuses to write a field it
didn't observe, because `unknown` and `mixed` are real answers and a confident guess would silently
steer every later skill wrong. It runs `dart analyze` and `flutter test` for real and records the
numbers, and if the repo is already red it stops and tells you, because you cannot tell your breakage
from breakage that was already there. It records which locales you actually ship, which is the one
field wired straight into a verifier — too many and Gate 1 fails on locales you don't have, too few
and RTL bugs ship. It asks before recording a deviation instead of enshrining an accident, and
preserves the ones you wrote. Then every session afterwards, a hook reads it back into context and
tells you if your Flutter version drifted or your design tokens went stale. And the way it proves it
detected rather than guessed is that **running it twice produces the same file.**

**A claim is not a result — including the claim "I understand this project."**
