<h1 align="center">FlutterYard</h1>

<p align="center">
  <strong>High-quality Flutter development skills and agents for Claude Code and Cursor.</strong><br>
  Every skill ends in a machine-checkable gate. Not advice — a command that passes or fails.
</p>

<p align="center">
  <a href="https://karimebrahemabdelaziz.github.io/FlutterYard/">Website</a> ·
  <a href="https://karimebrahemabdelaziz.github.io/FlutterYard/docs.html">Documentation</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <a href="https://github.com/KarimEbrahemAbdelaziz/FlutterYard/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/KarimEbrahemAbdelaziz/FlutterYard/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/KarimEbrahemAbdelaziz/FlutterYard/releases"><img alt="Release" src="https://img.shields.io/github/v/release/KarimEbrahemAbdelaziz/FlutterYard?sort=semver"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
</p>

```
dart analyze          → the code compiles and lints clean
Widgetbook + goldens  → the widget renders correctly in every state, theme, locale, and viewport
meetsGuideline        → it meets accessibility guidelines
Figma get_screenshot  → it matches the design, with zero hardcoded design values
Maestro on device     → the animation actually works on a real simulator, and the user approved it
```

Flutter is unusually good at telling you the truth about your code — the analyzer, the widget
tester, golden images, DevTools frame timings, and a real simulator are all one command away.
FlutterYard's premise is that an agent working in Flutter should be held to those tools rather than
to its own confidence.

> **A claim is not a result.** Work is done when a tool says so — or, for motion, when you say so.

## Install

**Claude Code** — as a plugin:

```bash
/plugin marketplace add KarimEbrahemAbdelaziz/FlutterYard
/plugin install flutteryard@flutteryard
```

**Cursor** — the same source tree, placed in your project:

```bash
git clone https://github.com/KarimEbrahemAbdelaziz/FlutterYard
FlutterYard/tools/install-cursor.sh /path/to/your/flutter/app
```

Then, in either, run `onboard`:

```
/flutteryard:onboard        # Claude Code
/onboard                    # Cursor
```

That writes `.flutteryard/profile.md` — your project's real conventions. Every other skill reads
it, which is how the kit stays opinionated for greenfield work and respectful of brownfield code
that made different, legitimate choices.

Skills and agents are byte-identical across both harnesses. Only the hook wiring differs, and one
adapter in `hooks/_lib.sh` handles it — see [`docs/cursor.md`](docs/cursor.md) for the parity table
and the one place Cursor is weaker.

Optional companions: **Figma MCP** (design tokens, node screenshots, motion curves), **Maestro
MCP** (`claude mcp add maestro -- maestro mcp`), **Widgetbook**, and `ffmpeg`. FlutterYard degrades
honestly without them — a gate that can't run is reported **SKIPPED with a reason**, never quietly
omitted.

## The two headline flows

**Figma → verified widget**

```
/flutteryard:design-system      sync Figma variables → Dart token accessors
/flutteryard:figma-to-widget    node → screenshot + tokens → widget → story → goldens → diff
```

Reads the existing catalogue first — half of "build this component" is usually already built.
Builds from **token accessors only**; a literal `Color(0xFF...)` is a defect, not a shortcut. Then
catalogues it (real states, light/dark, every locale + RTL, breakpoints, text scale 2.0) and
verifies it against goldens, `meetsGuideline`, and the Figma node.

**Reference video → verified animation**

```
/flutteryard:motion-from-video
```

Spec first: ffmpeg frame extraction → phases, durations, curves, stagger → confirmed by you
*before* any code. Implemented with one controller and `Interval`s, interruptible, reduced-motion
path included. Run on a **real simulator in `--profile` mode** via Maestro and recorded, cancel
path included. Then a side-by-side goes to you — **you give the verdict.** Never self-certified.

## What's inside

**16 skills**

| Foundation | Build | Verify | Ship |
|---|---|---|---|
| `onboard` | `feature` | `widgetbook` | `release` |
| `design-system` | `figma-to-widget` | `maestro` | |
| `architecture` | `figma-to-screen` | `golden-tests` | |
| `state-management` | `widget-craft` | `test-strategy` | |
| | `motion-from-video` | `code-review` · `perf-audit` | |

**7 agents** — `flutter-architect`, `flutter-engineer`, `flutter-ui-engineer`,
`flutter-motion-engineer`, `flutter-test-engineer`, `flutter-reviewer`, `flutter-perf-engineer`.
Build agents cannot review their own work; that's a boundary in each agent file, not a convention.

**8 hooks** — the deterministic layer, because prose rules get ignored and shell scripts don't.
They format and analyze every Dart edit, block hand-edits to generated files, block a second widget
in a file or a `Widget _buildX()` helper, and refuse to let the agent *finish* with a red analyzer
or an uncatalogued widget. Full table, with the event each binds to in both harnesses, in the
[hooks reference](https://karimebrahemabdelaziz.github.io/FlutterYard/docs.html#hooks).

## Watching a run

The hooks sit where the interesting things happen, so they're also the event source: every write,
analyzer result, block, command that genuinely ran, and gate that settled — one JSON line each in
`.flutteryard/run/events.jsonl`. The viewer renders that stream as a **gate board**, not a log tail:
where each gate stands (`pass` · `fail` · `skipped` *with its reason* · **awaiting you**), what's in
progress, and which gates were settled by a command that actually ran versus one a skill claimed.

```bash
tools/fy-viewer.sh ~/code/your-app          # → http://localhost:4321
viewer/demo-run.sh                          # see it with no Flutter project at all
```

`awaiting-you` is the state the kit is built around — a motion gate ends when *you* say the
animation is right. Zero dependencies, entirely optional, and `FY_TELEMETRY=0` turns it off.
Details in [`docs/viewer.md`](docs/viewer.md).

## Docs

The full reference lives at
**[karimebrahemabdelaziz.github.io/FlutterYard](https://karimebrahemabdelaziz.github.io/FlutterYard/)** —
every skill, agent, hook, gate and event, plus diagrams of both headline flows.

In-repo: [how-it-works](docs/how-it-works.md) · [examples](docs/examples.md) ·
[cursor](docs/cursor.md) · [viewer](docs/viewer.md) · [authoring](docs/authoring.md) ·
[the six gates](shared/verification-gates.md) · [releasing](docs/releasing.md)

**Pipelines** — one skill's full flow, annotated with the hooks and gates underneath it:
[onboard](docs/pipelines/onboard.md) (start here) ·
[figma-to-widget](docs/pipelines/figma-to-widget.md) ·
[motion-from-video](docs/pipelines/motion-from-video.md) ·
[feature](docs/pipelines/feature.md)

## Contributing

Issues and PRs welcome — start with [`CONTRIBUTING.md`](CONTRIBUTING.md), and
[`docs/authoring.md`](docs/authoring.md) if you're adding skill #17. The bar is the one the kit
sets for the agent: if an opinion can't be attached to a lint rule, a test, or a measured number,
it's decorative.

Prior art: [apexyard](https://github.com/me2resh/apexyard) — same idea that skills, agents and
hooks are the unit of engineering discipline, applied to one stack in depth instead of process
across many.

## License

[MIT](LICENSE) © Karem Ebrahim
