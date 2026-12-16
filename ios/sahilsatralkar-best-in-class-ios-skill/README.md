# Best-in-Class iOS Skill

An Agent Skill for designing, implementing, and reviewing native iOS and iPadOS apps in SwiftUI and UIKit. Give your agent a screen, a user task, or a symptom. The skill helps it trace the interaction through your project and identify what to verify on a simulator or device. If your agent can read Markdown, you can also share the [agent instructions](AGENTS.md) and the relevant app code directly.

This independent skill was inspired by Jordan Morgan’s *A Best-in-Class iOS App*. Jordan makes the full book series and companion Xcode project available for free. [Download the book and samples from the author](https://www.bestinclassiosapp.com/#downloads)

## Installation

Claude Code, Codex, and other clients that support Agent Skills load the same `SKILL.md` and `references/` folder. The optional `agents/openai.yaml` supplies the display name and suggested prompt for Codex. Claude.ai accepts the skill folder as a ZIP. For a chat or agent with no skill installer, see [Use the Markdown directly](#use-the-markdown-directly). [Agent Skills specification](https://agentskills.io/specification)

For the installation commands, clone this repository and run them from the clone. A private clone requires a GitHub account with access.

```sh
git clone https://github.com/sahilsatralkar/best-in-class-ios-skill.git
cd best-in-class-ios-skill
```

### Claude Code, Codex, Gemini CLI, and GitHub Copilot CLI

Choose one destination assignment from the table and run it in your shell. For a team installation, replace `/path/to/your/ios-project` with the root of the app repository.

| Agent | For all your local projects | For one project or team |
| --- | --- | --- |
| Claude Code | `skills_dir="$HOME/.claude/skills"` | `skills_dir="/path/to/your/ios-project/.claude/skills"` |
| Codex, Gemini CLI with Agent Skills support, GitHub Copilot CLI | `skills_dir="$HOME/.agents/skills"` | `skills_dir="/path/to/your/ios-project/.agents/skills"` |

Copy the whole folder so the agent can follow the links in `SKILL.md` to the seven guides.

```sh
mkdir -p "$skills_dir" && cp -R skills/best-in-class-ios-skill "$skills_dir/"
```

For a team installation, commit the copied folder in the app repository.

To update an unmodified installation, set `skills_dir` to the same destination you used above and run this from the root of your clone. The sync replaces changed files and removes retired files inside the installed `best-in-class-ios-skill/` folder.

```sh
git pull --ff-only &&
  rsync -a --checksum --delete skills/best-in-class-ios-skill/ "${skills_dir:?Set skills_dir to your installation destination}/best-in-class-ios-skill/"
```

Open a session in your iOS project and try one of these entry points.

| Agent | How to use the skill |
| --- | --- |
| Claude Code | Enter `/best-in-class-ios-skill Review the checkout form for VoiceOver focus after a failed save.` [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Codex | Type `$best-in-class-ios-skill`, select the skill, and describe the task. [Codex skills](https://developers.openai.com/codex/skills) |
| Gemini CLI | From the trusted project, run `gemini skills list` in the terminal or `/skills list` in a session. Look for `best-in-class-ios-skill [Enabled]` and check its location. Ask Gemini to use it for the task. [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| GitHub Copilot CLI | Check discovery with `/skills get best-in-class-ios-skill`. Include `/best-in-class-ios-skill` in the prompt with the flow you want reviewed. [GitHub Copilot CLI skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |

For another client that implements Agent Skills, copy the same folder into its documented skill directory and use its discovery or invocation mechanism.

### Claude.ai

From this clone, package the committed skill for upload.

```sh
git archive --format=zip --output=best-in-class-ios-skill.zip HEAD:skills best-in-class-ios-skill
```

With Skills and code execution enabled for your Claude account, open **Customize → Skills → + → Create skill → Upload a skill**. Select `best-in-class-ios-skill.zip` and enable it. [Claude custom skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

To verify the upload without sending a chat message, open the uploaded item. In the **Plugins** view, look for **✓ Added** and the entry `best-in-class-ios-skill` under **Skills**.

When you want a review, attach the relevant Swift files and ask, for example, “Use best-in-class-ios-skill to review this form and its Save handler. After an invalid save, can a VoiceOver user reach the first error? Give source locations and a device check.”

### Use the Markdown directly

When sharing this repository with an agent, point it to [AGENTS.md](AGENTS.md) and describe the iOS task. That file directs it to the skill, the relevant guide, and the app code it needs.

For an agent that can read your workspace, give it the path to `SKILL.md` in your clone or installed folder. This example assumes the agent can read this repository.

> Read `skills/best-in-class-ios-skill/SKILL.md` and follow its links relative to that file. Use the relevant guide to review the attached SwiftUI search screen. Check what happens when an older request finishes last. Explain the fix and give me a way to reproduce the problem.

For a text-only chat, paste the skill entry point and the relevant guide from the list below, followed by your task and the source code or design you want reviewed. For example, a VoiceOver focus review needs the accessibility guide, the form, and its validation handler. If the agent has no simulator access, ask for device checks you can run.

## Verified compatibility

| Client or workflow | What was verified |
| --- | --- |
| Codex CLI 0.154.0, Claude Code 2.1.332, Gemini CLI 0.71.1, GitHub Copilot CLI 1.0.117 | Each client discovered the skill from a project installation. |
| Claude.ai | The ZIP upload appeared as **Added**, with the expected skill name and `SKILL.md` entry. |
| Direct Markdown | A review of a SwiftUI search race followed the entry point into the interaction and responsiveness guides and produced a fix and reproduction steps. |

## Usage examples

After loading the skill, paste a prompt into your agent and point it to the relevant screen, action handler, or Xcode target. Replace the example feature names with ones from your app.

| Task | Prompt to try |
| --- | --- |
| iPad navigation | Design an iPad collection editor. A curator needs to compare two records and keep an unfinished edit when the window narrows. Recommend a navigation structure and explain how to test it. |
| VoiceOver form validation | Review the checkout form with VoiceOver. After an invalid save, can someone find and correct the first error? Give me findings and reproduction steps. Keep this read-only. |
| Dynamic Type layout | At the largest accessibility text size, the delivery address pushes the Edit button offscreen on a small iPhone. Adapt the row so the full address is readable and Edit is reachable. Check it with a long address at both default and maximum text sizes. |
| Stale search results | Fix search in the places list. Keep cached results visible during refresh. Add a test that holds the response for “San”, returns “Santa Fe” first, then releases “San”. The list should still show results for “Santa Fe”. |
| Scrolling performance | Our UIKit photo grid stutters the first time thumbnails appear. Use the attached Instruments trace to identify what stalls a frame, then suggest the smallest fix. Explain how to compare the same scroll on the same device with a cold image cache. |
| Undo after a list change | The same song appears twice in a playlist. Delete the second occurrence, insert another track at the top, then tap Undo. Fix the undo handler so it restores the removed occurrence between its original neighbors. Verify the first occurrence stays in place relative to the other tracks. |
| StoreKit purchases | Review our subscription screen for Ask to Buy. Follow a pending purchase through app termination and later approval. Use StoreKit testing to check that premium access stays locked while pending and unlocks after approval without a second purchase. |
| CloudKit sync | A note sometimes reverts when an upload finishes. Trace what happens if I save “first draft”, edit it to “final draft” while the first save is in flight, then relaunch. Propose a fix and a test that checks the final text on both devices after sync. |
| Universal links | Opening a shared recipe link from a terminated app briefly shows the recipe, then jumps back to yesterday’s selection. Trace link handling and scene restoration. Verify that the linked recipe opens once on cold launch and when the app is already running. |
| Widget gallery | Find out why our second widget previews in Xcode but never appears in the gallery. Trace its source file, target membership, and widget bundle. Give me the steps to verify the fix from a fresh install of the containing app. |

## What the skill covers

The entry point routes each task to the relevant guide. You can also read the guides directly. [Open the skill](skills/best-in-class-ios-skill/SKILL.md)

- [Design](skills/best-in-class-ios-skill/references/design.md) covers scope, navigation, feedback, and adaptive layouts.
- [Accessibility](skills/best-in-class-ios-skill/references/accessibility.md) covers VoiceOver focus, alternative inputs, text sizing, and custom controls.
- [Interaction](skills/best-in-class-ios-skill/references/interaction.md) covers search, undo, keyboard commands, purchases, and continuity.
- [Responsiveness](skills/best-in-class-ios-skill/references/responsiveness.md) covers launch time, scrolling, loading states, and optional downloads.
- [System integrations](skills/best-in-class-ios-skill/references/integrations.md) covers links, widgets, App Clips, notifications, sharing, and extensions.
- [Data and device capabilities](skills/best-in-class-ios-skill/references/data-and-device.md) covers CloudKit, protected data, capture, maps, and device conditions.
- [Xcode verification](skills/best-in-class-ios-skill/references/verification.md) covers target membership, built settings, simulator scenarios, and memory measurement.

## Source and credit

Jordan Morgan wrote *A Best-in-Class iOS App* and its companion samples. The skill and guides are independently written. The chapter audit maps the 58th edition (v1.2.0) to those guides, with examples of how techniques from the five sample targets apply to other apps. [Chapter audit](CHAPTER-AUDIT.md) · [Jordan Morgan’s free downloads](https://www.bestinclassiosapp.com/#downloads)

This skill was created using GPT 6.2 Astra Ultra.

## License

The original skill and documentation are available under the MIT License. You may use, modify, and redistribute them, including commercially, with the copyright and permission notice included in copies or substantial portions. The book and companion project are distributed separately by Jordan Morgan. [MIT License](LICENSE)
