# Apple HIG Skills

Practical design skills for AI agents, grounded in [Apple’s Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines).

21 focused skills for designers and engineers working on iOS, iPadOS, macOS, watchOS, tvOS, visionOS, and thoughtful web adaptations. All instructions and references are written in English.

## Install

```sh
npx skills@latest add CarlosZiegler/apple-hig-skills
```

Choose the skills and supported agent in the interactive installer. Requires Node.js and npm.

List available skills without installing:

```sh
npx skills@latest add CarlosZiegler/apple-hig-skills --list
```

Install only the principles and iOS skills:

```sh
npx skills@latest add CarlosZiegler/apple-hig-skills --skill apple-design-principles apple-design-ios
```

Install the complete collection for Codex:

```sh
npx skills@latest add CarlosZiegler/apple-hig-skills --skill '*' --agent codex
```

Add `--global` to install for your user account instead of the current project. Start a new agent session if newly installed skills are not discovered immediately.

The repository follows the folder structure supported by the [Skills CLI](https://github.com/vercel-labs/skills). No separate npm package is needed. According to the [skills.sh FAQ](https://skills.sh/docs/faq), directory rankings are populated through installation telemetry; publishing this repository does not guarantee immediate listing.

## Why use it?

A polished interface depends on decisions about hierarchy, navigation, interaction, feedback, accessibility, and platform conventions. These skills turn HIG topics into actionable workflows, review questions, and common mistakes to avoid.

Each skill loads only the references relevant to the task. Use a platform skill together with the appropriate design topic instead of loading the entire collection at once. Preserve the project’s framework and distinguish native Apple behavior from adaptations for the web.

## Reference

| Skill | What it covers | HIG topic references |
| --- | --- | ---: |
| [`apple-design-principles`](skills/apple-design-principles/SKILL.md) | Apply Apple’s eight principles to design decisions | 1 |
| [`apple-design-ios`](skills/apple-design-ios/SKILL.md) | Design and review native-feeling iPhone experiences | 2 |
| [`apple-design-platforms`](skills/apple-design-platforms/SKILL.md) | Adapt interfaces to iPad, Mac, Watch, and Apple TV | 5 |
| [`apple-design-foundations`](skills/apple-design-foundations/SKILL.md) | Apply typography, color, layout, materials, and icons | 12 |
| [`apple-design-accessibility`](skills/apple-design-accessibility/SKILL.md) | Review accessibility, VoiceOver, inclusion, and RTL | 4 |
| [`apple-design-navigation`](skills/apple-design-navigation/SKILL.md) | Choose navigation, hierarchy, tabs, and search patterns | 11 |
| [`apple-design-controls`](skills/apple-design-controls/SKILL.md) | Select controls and design robust data-entry behavior | 16 |
| [`apple-design-menus`](skills/apple-design-menus/SKILL.md) | Organize commands, contextual menus, and quick actions | 6 |
| [`apple-design-presentation`](skills/apple-design-presentation/SKILL.md) | Choose alerts, sheets, popovers, windows, and sharing | 8 |
| [`apple-design-content`](skills/apple-design-content/SKILL.md) | Design lists, charts, scrolling, images, and status | 15 |
| [`apple-design-patterns`](skills/apple-design-patterns/SKILL.md) | Design onboarding, recovery, sharing, and app lifecycle | 15 |
| [`apple-design-media`](skills/apple-design-media/SKILL.md) | Design audio, video, haptics, sharing, and photo flows | 9 |
| [`apple-design-inputs`](skills/apple-design-inputs/SKILL.md) | Design touch, keyboard, pointer, Pencil, and hardware input | 11 |
| [`apple-design-spatial`](skills/apple-design-spatial/SKILL.md) | Design comfortable visionOS and augmented-reality UX | 6 |
| [`apple-design-system-experiences`](skills/apple-design-system-experiences/SKILL.md) | Design widgets, Live Activities, Siri, and system entry points | 13 |
| [`apple-design-privacy-identity`](skills/apple-design-privacy-identity/SKILL.md) | Design permissions, accounts, sign-in, and ID verification | 4 |
| [`apple-design-commerce`](skills/apple-design-commerce/SKILL.md) | Design checkout, subscriptions, Wallet, and merchant payments | 4 |
| [`apple-design-health`](skills/apple-design-health/SKILL.md) | Design health, care, research, and workout experiences | 5 |
| [`apple-design-connected-technologies`](skills/apple-design-connected-technologies/SKILL.md) | Design CarPlay, Home, maps, iCloud, NFC, and Messages UX | 6 |
| [`apple-design-ai`](skills/apple-design-ai/SKILL.md) | Design useful, controllable AI and prediction experiences | 2 |
| [`apple-design-games`](skills/apple-design-games/SKILL.md) | Adapt game UX, controls, and Game Center to Apple devices | 3 |

The collection contains **158 HIG topic references**, plus **one additional iOS implementation and review procedure**. The source inventory records **173 discovered pages**: 158 articles and 15 navigation pages.

## Usage examples

```text
Use apple-design-principles to review this onboarding flow.
Explain the most important tradeoffs and propose concrete improvements.
```

```text
Use apple-design-ios and apple-design-accessibility to improve this
React Native screen. Preserve the framework and review navigation,
large text, VoiceOver, touch targets, and recovery states.
```

```text
Use apple-design-foundations to improve this website’s typography,
color, hierarchy, and materials. Adapt the principles to the web
without claiming that CSS effects are native Apple components.
```

```text
Use apple-design-system-experiences to design a delivery widget
and Live Activity, including stale data and privacy states.
```

In Codex, you can also invoke a skill explicitly with `$apple-design-ios` or another skill name. Automatic selection and invocation syntax depend on the agent.

## Where the content comes from

The primary source is the [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines), including [Design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles) and [Designing for iOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-ios).

The initial source inventory was checked on **September 8, 2026**. The collection was created with Codex using the skill-creator workflow, organizing the discovered HIG articles into focused skills with task instructions, checklists, pitfalls, and links to official documentation.

[SOURCE-INVENTORY.json](SOURCE-INVENTORY.json) records page titles, official URLs, coverage assignments, reference paths, check dates, and source hashes. Hashes record the source material used during preparation; they do not certify that Apple’s current pages are unchanged.

These files contain practical summaries and original operational guidance. They are not a full reproduction of Apple’s documentation, images, videos, downloadable assets, or specification tables. Topic coverage does not mean every detail of every article is included. Consult the linked Apple pages for current specifications, availability, and authoritative guidance.

This is an independent community project, not an official Apple product and not endorsed by Apple.

## Repository structure

```text
apple-hig-skills/
├── README.md
├── LICENSE
├── SOURCE-INVENTORY.json
└── skills/
    ├── apple-design-principles/
    │   ├── SKILL.md
    │   ├── agents/openai.yaml
    │   └── references/
    ├── apple-design-ios/
    └── ...
```

`SKILL.md` contains the skill name, discovery description, workflow, and reference routing. `references/` contains focused topic guidance. `agents/openai.yaml` provides Codex-specific display metadata; the core Markdown skills can be used by other compatible agents.

## Contributing

Keep contributions in English. Link to the relevant official Apple source, distinguish source guidance from implementation recommendations, and avoid copying full articles or redistributing Apple assets. Keep each skill focused and update the source inventory when adding or refreshing a topic. Verify relative links and confirm discovery with the CLI’s `--list` option before submitting a pull request.

## Credits and license

Maintained by [Carlos Ziegler](https://github.com/CarlosZiegler).

Repository organization and the simple installation-first presentation are inspired by [Emil Kowalski’s skills repository](https://github.com/emilkowalski/skills). This repository contains our Apple HIG skill collection, not a copy of Emil’s skill content.

Original repository contributions are available under the [MIT License](LICENSE). Apple’s documentation, trademarks, and other third-party material remain the property of their respective owners and are not relicensed by this project.
