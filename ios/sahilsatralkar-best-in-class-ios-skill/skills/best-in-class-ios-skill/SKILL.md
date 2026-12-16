---
name: best-in-class-ios-skill
description: Design, implement, or review SwiftUI and UIKit flows for iOS and iPadOS. Use for app polish, navigation, accessibility, responsiveness, and system integrations such as widgets, sharing, or sync.
---

# Best-in-Class iOS Skill

Start with the task a person opened the app to finish. For example, in a field notes app, “capture an observation before the subject moves” gives you a way to judge an account prompt, a camera permission request, and the time it takes to save. An abstract request to “make it native” gives you much less.

## Work in the app

1. **Find the real path.** Read the relevant view or controller, its model and action handlers, and the code that presents it. For a system integration, follow the path through the host app and any participating targets. Identify the supported OS versions, UI framework, and existing conventions before choosing an API. In a greenfield design, use the brief to identify the audience, starting state, and first useful outcome.
2. **Choose the kind of work requested.** For a design decision, compare the options in terms of the person's task and give a concrete interaction or acceptance scenario. For a review, trace the behavior and lead with the findings that block the task or risk someone's work. For an implementation, make the change through the existing entry point and data model. Honor a narrower request such as reviewing only one screen.
3. **Read the relevant reference.** The table below routes by the problem observed. Follow a second reference when the same flow crosses a boundary, such as a list refresh that also displaces VoiceOver focus.
4. **Test the consequence.** Run the ordinary path and the variation most likely to break the promise made by the UI. For example, after undoing a deletion, reopen the list and check the item and its original location. Use project tests, a simulator, hardware, or direct code inspection as appropriate. Identify which behavior you observed and which still needs a device, account, or service to confirm.

| When the task involves | Read |
| --- | --- |
| Product scope, first-run design, tabs versus hierarchy, sheets, adaptive layout, visual hierarchy, copy or feedback | [Design decisions](references/design.md) |
| An action that's hard to find, announce, reach, read or perform using assistive technology | [Accessibility](references/accessibility.md) |
| Onboarding, search, editing and undo, localization, SF Symbols, keyboard or pointer input, state restoration, purchases or moving data in and out | [Interaction](references/interaction.md) |
| Slow launch, scrolling hitches, asynchronous loading, stale results, refresh or optional downloads | [Responsiveness](references/responsiveness.md) |
| Getting into or out of an app through a link, scene, App Clip, shortcut, Spotlight, notification, extension, print action or widget | [System entry points and sharing](references/integrations.md) |
| CloudKit and CKSyncEngine, account changes, permission boundaries, power, maps, drawing, camera, photos or on-device analysis | [Data and device capabilities](references/data-and-device.md) |
| A widget missing from the gallery, a share extension that stays open, scheme-only behavior, preview-only resources, simulator evidence or memory measurement | [Xcode verification](references/verification.md) |

For a broad audit, select representative journeys from the actual product and name the coverage. Anchor each finding to a screen, symbol, or configuration, describe who encounters it, and give a way to reproduce or confirm the fix. Put a blocked task or lost draft ahead of a cosmetic inconsistency. If a preference is the only reason for a proposed change, present it as a design choice.

Use the host project's deployment target and installed SDK to check API availability. Adopt newer behavior when it serves the requested flow and provide a supported path for older systems the app ships on. A teaching example can illustrate an interaction while leaving storage, error handling, or target registration for a real app to supply.

Inspired by Jordan Morgan’s *A Best-in-Class iOS App*, 58th edition. [Download the free book and companion project](https://www.bestinclassiosapp.com/#downloads)
