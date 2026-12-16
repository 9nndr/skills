# ios-skills

**iOS HIG Skills — 15 agent skills.**

An iOS 26/27 Human Interface Guidelines field manual for coding agents — concrete point values, Liquid Glass behavior, current SwiftUI APIs. Dispatcher + 14 reference skills.

Works with any agent that reads markdown skills: Claude Code, Codex CLI, Gemini CLI, Copilot, Cursor.

## Install

```bash
npx skills add jpoindexter/ios-skills
```

Or manually: clone and symlink the folders under `skills/` into your agent's skills directory (e.g. `~/.claude/skills/`).

## The Skills

| Skill | Covers |
|---|---|
| [`ios`](skills/ios/SKILL.md) | Use when the user invokes /ios, or when starting ANY native iOS/SwiftUI screen, component, flow, or review and it's unclear which ios-* skills apply. Dispatc… |
| [`ios-accessibility`](skills/ios-accessibility/SKILL.md) | iOS accessibility applied — Dynamic Type (built-in styles + AX1–AX5 sizes, @ScaledMetric, custom-font relativeTo, AX5 testing), VoiceOver (labels/values/hint… |
| [`ios-app-icon-and-app-store`](skills/ios-app-icon-and-app-store/SKILL.md) | iOS app icon + App Store presence applied — the icon design grid (single focal mark, no words, full-bleed, no baked mask), the iOS 26 Icon Composer layered/L… |
| [`ios-charts-and-data-visualization`](skills/ios-charts-and-data-visualization/SKILL.md) | iOS Swift Charts applied — picking the right mark for the intent (trend→line/area, comparison→bar, composition→stacked/sector, single value→Gauge/ring), the … |
| [`ios-color-and-materials`](skills/ios-color-and-materials/SKILL.md) | iOS semantic system colors, dark mode, and material levels per Apple HIG (iOS 26 shipping baseline; iOS 27 / WWDC 2026 current cycle). Covers why you never h… |
| [`ios-components`](skills/ios-components/SKILL.md) | Apple HIG component rules for native iOS 26 — bars (tab/nav/toolbar/search incl. floating + concentric corners), buttons (44pt hit region, prominence, roles,… |
| [`ios-flows-and-patterns`](skills/ios-flows-and-patterns/SKILL.md) | Apple HIG behavioral patterns for native iOS — onboarding, launch screens, loading, modality decisions, feedback, settings, search, privacy & permission flow… |
| [`ios-gestures-and-haptics`](skills/ios-gestures-and-haptics/SKILL.md) | iOS gestures and haptics applied — the standard system gestures (tap, long-press, swipe, pan, pinch, rotate, edge-swipe back) and the rule never to override … |
| [`ios-layout-and-grid`](skills/ios-layout-and-grid/SKILL.md) | iOS layout & spacing for iPhone — the 8pt grid convention + 4pt sub-grid, real Apple layout numbers (16/20pt system margins, safe-area insets, 44/49/50pt bar… |
| [`ios-liquid-glass-swiftui`](skills/ios-liquid-glass-swiftui/SKILL.md) | iOS 26/27 Liquid Glass design language + the SwiftUI APIs that implement it, sourced from Apple's WWDC25 sessions 219/323, the WWDC26 Liquid Glass v2 refinem… |
| [`ios-motion-and-animation`](skills/ios-motion-and-animation/SKILL.md) | iOS motion applied — the SwiftUI animation model (withAnimation, .animation(_:value:)), the modern spring-first defaults (.smooth/.snappy/.bouncy with durati… |
| [`ios-sf-symbols-and-icons`](skills/ios-sf-symbols-and-icons/SKILL.md) | SF Symbols usage (weights, scales, the four rendering modes, fill-vs-outline variants, animations, SF Symbols 7 gradients/Draw + SF Symbols 8, accessibility … |
| [`ios-typography`](skills/ios-typography/SKILL.md) | iOS typography applied — the SF family system (SF Pro / Pro Rounded / Mono / New York), Dynamic Type built-in text styles + their point sizes, weights to pre… |
| [`ios-widgets-and-live-activities`](skills/ios-widgets-and-live-activities/SKILL.md) | iOS home/lock-screen widgets and Live Activities applied — WidgetKit (Widget, TimelineProvider, TimelineEntry, reload policy + refresh budget), the system & … |
| [`ios26-hig-patterns`](skills/ios26-hig-patterns/SKILL.md) | iPhone-specific Apple Human Interface Guidelines, iOS 26 (Liquid Glass) baseline through iOS 27 (WWDC 2026, Liquid Glass v2) — the floating tab bar and how c… |

## License

MIT — see [LICENSE](LICENSE).

## A task to try

Inspect a settings row at larger text sizes. Check whether the label, value and available action remain legible.

Open [ios-typography](skills/ios-typography/SKILL.md).
