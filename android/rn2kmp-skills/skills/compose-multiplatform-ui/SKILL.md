---
name: compose-multiplatform-ui
description: Design, implement, port, or review interfaces in Compose Multiplatform. Use for new screens, pixel-perfect ports, shared design systems, adaptive iOS and Android controls, or visual parity checks. Works with standalone Compose apps and Compose screens hosted by React Native.
license: Apache-2.0
---

# Build Compose Multiplatform UI

1. **Define the reference.** For a port or redesign, read the current UI and capture the relevant states on each target before editing. Work from the approved design or running app and preserve platform differences unless the user asks to change them. For new UI, establish the visual direction with the app’s design system, the user’s brief, and representative content.
2. **Research before building.** Check existing project components, Compose and platform APIs, and maintained libraries before implementing a control or adding a dependency. Compare the candidate’s appearance, interaction, accessibility, platform support, and compatibility with the project. Read [design and implementation](references/design-and-implementation.md) for what to inspect and how to structure the screen.
3. **Choose the implementation per control.** Reuse the app’s Compose components and design tokens. Preserve custom controls where they define the reference. For a native iOS feel, match the expected control behavior, including gestures and dismissal. Use [platform controls](references/platform-controls.md) to choose between Calf, custom Compose, and platform APIs, and check which layer owns navigation.
4. **Verify the shipped experience.** Launch the real screen on every target in scope. For a port, compare each platform against its own baseline under matching conditions and exercise the same behaviors. For a new screen, compare against the brief or approved design and test representative content and states. Follow [visual and interaction review](references/visual-review.md) and report the evidence and any remaining differences or unverified targets.
