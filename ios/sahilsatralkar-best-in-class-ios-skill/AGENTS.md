# Using the Best-in-Class iOS Skill

When someone points you to this repository for help with an iOS or iPadOS app, start with [the skill entry point](skills/best-in-class-ios-skill/SKILL.md). You can read it directly from a checkout or through a repository viewer you have access to. Resolve its guide links relative to the directory containing `SKILL.md`.

1. **Find the task and the app.** Use the screen, interaction, symptom, and source the user has already provided. If the repository link is all you have, ask which flow they want help with and whether they want a design decision, review, or implementation. If you cannot access the repository, ask for the skill folder or the entry point and relevant guide.
2. **Choose a guide.** Use the table in `SKILL.md` to pick the reference that addresses the task. For example, if VoiceOver stays on Save after validation fails, read the accessibility guide and trace the form’s Save handler, error presentation, and focus binding in the user’s app.
3. **Work in the target app.** For a review, give findings with source locations and reproduction steps. For a design request, explain the tradeoff against the user’s task. For an implementation, follow the app’s own instructions and change the code that owns the behavior. If the app is inaccessible, ask for the relevant view, handler, or design.
4. **Report what you verified.** Name the build, test, or interaction you actually ran. If you only inspected source, describe the simulator or device check someone can use to confirm the result.

For a request to install or package the skill, use the [installation instructions](README.md#installation) for the user’s client. The [chapter audit](CHAPTER-AUDIT.md) is available when the user asks how guidance relates to Jordan Morgan’s book.
