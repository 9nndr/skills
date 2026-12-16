# Formforge v1.0.0

**Maximum taste. Minimum waste.**

Formforge is a frontend skill for coding agents. Plan a flow, ship a responsive interface or review an existing one. Each command opens one playbook. All demos and animated SVGs work offline.

## Install and use

1. Clone this repository and copy `skills/formforge/` into your agent’s skills directory. Keep [SKILL.md](skills/formforge/SKILL.md) at the root of that copy.
2. Keep the checkout for the Python 3.9+ checks. No package installation, build or API key is required.
3. Select Formforge in your agent. Send a prompt such as `/formforge shape checkout` or `/formforge audit the account menu`. In a client that reserves slash syntax, include the invocation in a message to the skill.

The [router](skills/formforge/SKILL.md#slash-command-router) interprets these prompts within the skill. It reads available PRODUCT.md and DESIGN.md files and inherits existing UI tokens. The brief takes priority over aesthetic warnings. Planning and review return findings. Ask for implementation or fixes to change code.

## Command cheatsheet

The optional target can be a file, route, component or user task. See the [command index](skills/formforge/commands/INDEX.md).

| Prompt | Outcome |
| --- | --- |
| [`/formforge init`](skills/formforge/commands/init.md) | Capture product facts and design tokens |
| [`/formforge shape [target]`](skills/formforge/commands/shape.md) | Plan a user journey before implementation |
| [`/formforge craft [target]`](skills/formforge/commands/craft.md) | Build and verify a complete surface |
| [`/formforge critique [target]`](skills/formforge/commands/critique.md) | Review hierarchy and task clarity |
| [`/formforge audit [target]`](skills/formforge/commands/audit.md) | Measure accessibility, layout and performance |
| [`/formforge verify`](skills/formforge/commands/verify.md) | Run the eight release gates |
| [`/formforge polish [target]`](skills/formforge/commands/polish.md) | Finish spacing, copy and focus states |
| [`/formforge bolder [target]`](skills/formforge/commands/bolder.md) | Strengthen one focal point |
| [`/formforge quieter [target]`](skills/formforge/commands/quieter.md) | Reduce competing decoration |
| [`/formforge distill [target]`](skills/formforge/commands/distill.md) | Reduce the path to the core action |
| [`/formforge typeset [target]`](skills/formforge/commands/typeset.md) | Assign type roles and responsive scales |
| [`/formforge colorize [target]`](skills/formforge/commands/colorize.md) | Build a contrast-tested semantic palette |
| [`/formforge animate [target]`](skills/formforge/commands/animate.md) | Add motion with a stable resting frame |
| [`/formforge harden [target]`](skills/formforge/commands/harden.md) | Protect failure and edge states |
| [`/formforge onboard [target]`](skills/formforge/commands/onboard.md) | Design the first successful action |
| [`/formforge extract [target]`](skills/formforge/commands/extract.md) | Consolidate repeated UI into primitives |

## Local checks

Run from the repository root. Regenerate indexes after changing catalog paths or metadata. The default check also detects stale indexes.

```sh
python3 scripts/validate.py --write-indexes
python3 scripts/validate.py --check
python3 scripts/validate.py --lint-ui skills/formforge/laboratory/
```

The [validator](scripts/validate.py) checks local references, IDs, code examples and SVG safety offline. UI lint accepts an HTML file, CSS file or directory. Follow static checks with keyboard, contrast, motion and responsive tests. [CI](.github/workflows/validate.yml) runs both checks on pushes and pull requests.

## Repository map

```text
.
├── .github/workflows/validate.yml
├── .gitignore
├── CHANGELOG.md
├── LICENSE
├── README.md
├── scripts/validate.py
└── skills/formforge/
    ├── SKILL.md
    ├── LICENSE
    ├── commands/      16 playbooks and a command index
    ├── references/    10 rulebooks
    ├── atlas/         11 categories × 10 tastes
    ├── assets/        15 animated SVGs and usage records
    ├── laboratory/    12 demos, recipes, gallery and shared styles
    ├── observatory/
    │   ├── sources/       96 source notes
    │   └── case-studies/  36 structural analyses
    └── knowledge/     5 project templates
```

Open the [demo gallery](skills/formforge/laboratory/index.html) locally to try [animated wallpaper](skills/formforge/laboratory/line-field/demo.html#animated-wallpaper) and [scroll effects](skills/formforge/laboratory/scroll-reveal/demo.html#scroll-effects). Browse [techniques](skills/formforge/atlas/INDEX.md), [recipes](skills/formforge/laboratory/INDEX.md), [sources and studies](skills/formforge/observatory/INDEX.md) or [project templates](skills/formforge/knowledge/INDEX.md).

Copy an [animated SVG](skills/formforge/assets/INDEX.md) inline for currentColor and motion controls. Keep typography, clipping and UI chrome in HTML and CSS. The [motion guide](skills/formforge/references/motion-and-interactions.md) includes a stop control.

## 10-taste matrix

Compare two contrasting directions for PERSUADE or EXPERIENCE surfaces. Choose one and apply its type, colors, and surface grammar. Follow pinned brief choices. The [font library](skills/formforge/references/fonts-and-type-systems.md) includes stylesheet requests, token values, axes, fallbacks, and licensing notes.

| Taste | Direction |
| --- | --- |
| T01 Swiss | Editorial alignment, measured type and hairline rules |
| T02 Industrial | Direct labels, tactile controls and machining cues |
| T03 Archival Print | Warm stock, readable serif and disciplined marginalia |
| T04 Neo-Brutalist | Visible structure, hard offsets and a single acid accent |
| T05 Dark Telemetry | Low-glare panels, precise status and tabular numbers |
| T06 Editorial Luxury | Sculptural type, restrained contrast and focal light |
| T07 Botanical | Linen, soft color and long reading rhythms |
| T08 Retro Terminal | Bitmap display, phosphor and stable readouts |
| T09 Spatial Glass | Bounded translucency and opaque reading areas |
| T10 Kinetic Campaign | Strong type, bright color blocks and purposeful motion |

## Steering verbs

In ordinary prompts, use **shape**, **bolder**, **quieter**, **distill**, **clarify**, **typeset**, **delight**, **harden**, **onboard**, **extract**, or **polish** to name the change. The [creative direction guide](skills/formforge/references/creative-direction.md) defines each verb. The [verification guide](skills/formforge/references/verification-and-critique.md) covers severity, batched repairs and evidence.

See the [release notes](CHANGELOG.md). Formforge is MIT licensed. See the [repository license](LICENSE) and [installed skill license](skills/formforge/LICENSE).
