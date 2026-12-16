# How FlutterYard fits together

Four moving parts: a **profile** that records what your project actually is, **skills** that read it,
**agents** that do the work, and **hooks** + **gates** that refuse to take anyone's word for it.

---

## The system

```mermaid
flowchart LR
  subgraph repo["Your Flutter repo"]
    direction TB
    src["lib/ · test/ · pubspec.yaml"]
    prof[".flutteryard/profile.md<br/><i>what this project is</i>"]
    ds[".flutteryard/design-system.md<br/><i>token → Dart accessor</i>"]
  end

  subgraph fy["FlutterYard plugin"]
    direction TB
    skills["16 skills<br/><i>how to do the work</i>"]
    agents["7 agents<br/><i>who does it</i>"]
    hooks["8 hooks<br/><i>what is enforced</i>"]
  end

  subgraph surf["Verification surfaces"]
    direction TB
    tool["dart analyze<br/>flutter test"]
    wb["Widgetbook<br/>goldens + a11y"]
    fig["Figma MCP"]
    mae["Maestro MCP<br/>+ simulator"]
    you(["You"])
  end

  onboard["flutteryard:onboard"] -->|writes| prof
  dsskill["flutteryard:design-system"] -->|writes| ds
  fig -->|get_variable_defs| dsskill

  prof -->|"every skill reads first"| skills
  ds -->|"the only allowed vocabulary"| skills
  skills -->|dispatch| agents
  agents -->|"Write / Edit"| hooks
  hooks -->|"blocks on error"| src
  hooks -->|"formats + analyzes"| tool

  src --> tool
  src --> wb
  agents -->|"get_screenshot · get_motion_context"| fig
  agents -->|"run · take_screenshot · record"| mae
  mae -->|"recording + comparison"| you
  you -->|"approve / iterate"| agents

  classDef sig stroke-width:2px
  class you,prof,ds sig
```

Two things this shows that prose doesn't:

**The edit path is intercepted.** Agents never write straight to disk. Every `Write`/`Edit` passes
through `dart-format-analyze`, which formats the file, runs the analyzer on it, and **blocks with the
real error text** if it fails. The agent cannot proceed on code that doesn't compile.

**The loop closes on a person.** Every other arrow ends at a tool. The Maestro arrow ends at *you* —
and comes back. That return arrow is the only exit condition for motion work.

---

## The gate ladder

Verification gets more expensive and more conclusive from left to right. Only the last one needs a
human, and only because no tool can judge whether motion feels right.

```mermaid
flowchart LR
  g0["<b>Gate 0</b><br/>Static<br/><i>~1s · automatic</i>"]
  g1["<b>Gate 1</b><br/>Widgetbook<br/><i>~10s</i>"]
  g2["<b>Gate 2</b><br/>Figma parity<br/><i>~30s</i>"]
  g3["<b>Gate 3</b><br/>Device<br/><i>minutes</i>"]
  g4["<b>Gate 4</b><br/>Behaviour<br/><i>~5s</i>"]
  g5["<b>Gate 5</b><br/>Performance<br/><i>minutes</i>"]

  g0 --> g1 --> g2 --> g3
  g0 --> g4
  g1 --> g5

  g0 -.->|"hook, no prompting"| a0["dart format<br/>dart analyze"]
  g1 -.-> a1["stories · goldens<br/>meetsGuideline"]
  g2 -.-> a2["get_screenshot diff<br/>0 hardcoded values"]
  g3 -.-> a3["Maestro on device<br/><b>+ your approval</b>"]
  g4 -.-> a4["flutter test<br/>changed-file coverage"]
  g5 -.-> a5["profile mode<br/>frame timings"]
```

| Change | 0 | 1 | 2 | 3 | 4 | 5 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Any Dart edit | ● | | | | | |
| New or changed widget | ● | ● | | | | |
| Widget built from a design | ● | ● | ● | | | |
| Animation, gesture, transition | ● | | | ● | | ● |
| Business logic | ● | | | | ● | |
| Scrollable or heavy subtree | ● | ● | | | | ● |
| Release build | ● | ● | | ● | ● | |

A gate that can't run is reported **SKIPPED with a reason**. A skipped gate is an honest result; a
silently omitted one is a lie about the state of the code.

---

## Flow: Figma → verified widget

```mermaid
sequenceDiagram
  participant You
  participant Skill as figma-to-widget
  participant DS as design-system.md
  participant Figma as Figma MCP
  participant Code as Your repo
  participant Test as flutter test

  You->>Skill: "build the quantity stepper from node 412:88"
  Skill->>DS: read token map
  alt stale >14 days
    Skill->>Figma: get_variable_defs
    Figma-->>DS: refresh + report drift
  end
  Skill->>Code: scan existing catalogue
  Note over Skill,Code: half of "build this" is already built
  Skill->>Figma: get_screenshot · get_metadata · get_code_connect_map
  Skill->>Code: widget from token accessors only
  Skill->>Code: story + scenarios + designLink
  Skill->>Test: goldens + meetsGuideline
  Test-->>Skill: pass / fail
  Skill->>Figma: compare render to node
  Skill-->>You: gates + every judgement call made
```

The step people skip is the third one — reading the catalogue before generating. It's why generated
UI looks foreign in an existing app, and why duplicate buttons accumulate.

→ **[`docs/pipelines/figma-to-widget.md`](pipelines/figma-to-widget.md)** walks this same flow step
by step, with every hook that fires underneath it and every gate that has to settle.

---

## Flow: reference video → verified motion

The distinctive one. Note where it terminates.

```mermaid
flowchart TB
  vid["Reference video<br/><i>or Figma get_motion_context</i>"]
  spec["<b>Motion spec</b><br/>phases · durations · curves · stagger"]
  ok{"You confirm<br/>the spec?"}
  impl["Implement<br/><i>one controller + Intervals</i>"]
  run["Run on device<br/><i>--profile mode</i>"]
  rec["Maestro records<br/><i>incl. mid-flight cancel</i>"]
  cmp["ffmpeg side-by-side"]
  verdict{"Your verdict"}
  done(["Done"])

  vid -->|"ffmpeg frame extraction"| spec
  spec --> ok
  ok -->|"no — corrections"| spec
  ok -->|yes| impl
  impl --> run --> rec --> cmp --> verdict
  verdict -->|"timing / easing / structure off"| impl
  verdict -->|approved| done

  classDef human stroke-width:2px
  class ok,verdict,done human
```

Two loops, both ending at a person:

1. **Spec before code.** Correcting a table costs a minute; correcting an implementation costs an hour.
2. **Iterate until approved.** "Looks close enough to me" is not a pass. If iteration 5 hasn't
   converged, the skill stops and proposes a different approach rather than grinding the same knob.

→ **[`docs/pipelines/motion-from-video.md`](pipelines/motion-from-video.md)** walks this flow step by
step — the two human loops, why the hooks go quiet here, and the semantics that serve accessibility,
Gate 1 and Gate 3 at once.

---

## Which skill, which agent

| You want to… | Skill | Agent | Gates |
|---|---|---|---|
| Start in a new repo | [`onboard`](pipelines/onboard.md) | — | 0 |
| Know the current token values | `design-system` | — | 0 |
| Structure an app or feature | `architecture` | `flutter-architect` | 0 + layers |
| Add state to a feature | `state-management` | `flutter-engineer` | 0, 4 |
| Scaffold a feature slice | `feature` | `flutter-engineer` | 0, 1, 4 |
| Build a widget from Figma | `figma-to-widget` | `flutter-ui-engineer` | 0, 1, 2 |
| Build a whole screen from Figma | `figma-to-screen` | `flutter-ui-engineer` | 0, 1, 2 + layers |
| Catalogue or cover a widget | `widgetbook` | `flutter-ui-engineer` | 0, 1 |
| Clean up widget code | `widget-craft` | `flutter-engineer` | 0, 1 |
| Build an animation | `motion-from-video` | `flutter-motion-engineer` | 0, 1, 3, 5 |
| Drive the app on a device | `maestro` | `flutter-motion-engineer` | 3 |
| Add or fix tests | `test-strategy` | `flutter-test-engineer` | 0, 4 |
| Add visual regression | `golden-tests` | `flutter-test-engineer` | 1 |
| Review a diff | `code-review` | `flutter-reviewer` | all |
| Fix jank | `perf-audit` | `flutter-perf-engineer` | 0, 1, 5 |
| Cut a release | `release` | — | 0, 1, 3, 4 |

Build agents cannot review their own work — that boundary is written into each agent file, not left
as a convention. For `flutter-reviewer` it is stronger than a convention: it has no `Edit`/`Write`
tools at all, in either harness.

→ **[`docs/pipelines/feature.md`](pipelines/feature.md)** walks the widest flow — where four agents
and five skills compose, and where that boundary is doing real work.

---

## The eight hooks

| Hook | Fires on | Effect |
|---|---|---|
| `dart-format-analyze` | `PostToolUse` Write/Edit | Formats, analyzes, **blocks** on error with the real analyzer text. FVM-aware |
| `block-generated-edit` | `PreToolUse` Write/Edit | **Blocks** hand-edits to `*.g.dart`, `*.freezed.dart`, `*.mocks.dart`, `*.gr.dart` |
| `require-story-for-widget` | `PostToolUse` Write/Edit | Advisory: new public widget with no story → Gate 1 blind spot |
| `session-profile-check` | `SessionStart` | Loads the profile into context; warns on Flutter drift and tokens stale >14 days |
| `stop-gate` | `Stop` | **Refuses the finish** while the analyzer is red on files the task changed |
| `observe-command` | `PostToolUse` Bash | Never blocks. Classifies what actually ran and settles the gate it maps to |
| `widget-structure` | `PostToolUse` Write/Edit | **Blocks** a second widget in a file, or a `Widget _buildX()` method/getter — both are rebuild-cost rules |
| `widget-gate` | `Stop` | **Refuses the finish** when a touched widget has no story, no golden, or a missing locale. Gate 1 at task granularity |

Hooks degrade to a silent no-op on any missing dependency. A hook that breaks your session is worse
than one that doesn't run.

The last two are also the event source. Every hook appends a structured step to
`.flutteryard/run/events.jsonl`, which is what [the viewer](viewer.md) renders — the gate board, the
step in progress, and the gates waiting on a human:

```
 hooks/*.sh ──┐
              ├─→  .flutteryard/run/events.jsonl  ──→  viewer/serve.dart  ──→  browser
 fy-event   ──┘         (a skill reports intent)            read-only, SSE
```
