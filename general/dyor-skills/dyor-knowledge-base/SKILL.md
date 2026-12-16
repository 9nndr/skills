---
name: dyor-knowledge-base
description: A summary of all names and descriptions of skills in the dyor/skills repository, used to guide importing relevant skills.
version: 1.10.0
---

# Skill: dyor-knowledge-base

## Overview
This skill acts as a repository of knowledge about available skills in the `dyor/skills` ecosystem. It helps identify which skills are available and how to import them when needed.

## Available Skills

### Standalone Skills

- **`adapty-store-payments`**
  - **Description**: Set up, test and launch consumable in-app purchases through Adapty on Google Play and the App Store: store and Adapty setup order, crediting from the webhook (sandbox credited with a cap), pre-launch testing on TestFlight and Play license testing, launch sequences and a symptoms table. Each app's progress lives in its own repo (`distribution/payments.md`).
  - **URL**: `https://github.com/dyor/skills/tree/main/adapty-store-payments`

- **`android-review`**
  - **Description**: Conducts an exhaustive, rigorous Android and Kotlin Multiplatform (KMP) code review following Android Studio principal code review standards; its release gate also checks release-naming and build numbers.
  - **URL**: `https://github.com/dyor/skills/tree/main/android-review`

- **`kmp-review`**
  - **Description**: Pre-release review for KMP apps. Say "/kmp-review for release": scans for R8 and a minified build that actually runs, committed API keys and secrets (including git history), unfinished code (stubs, TODOs, empty actuals, dev URLs), iOS release hygiene, discovers which skills to invoke, checks Android docs via the android CLI, runs a KMP-aware code review, and checks the version follows the release-naming convention, and ends with a ship / ship-after-fixes / block verdict.
  - **URL**: `https://github.com/dyor/skills/tree/main/kmp-review`

- **`agentic-test-driven-development`**
  - **Description**: A visual test-driven development loop for Compose apps using Compose HotSwan for Android device testing. Navigates the live app, edits code, hot-reloads, and produces a markdown report that embeds before/after screenshots.
  - **URL**: `https://github.com/dyor/skills/tree/main/agentic-test-driven-development`

- **`app-store-assets`**
  - **Description**: Refreshes an app's App Store and Google Play screenshots (captioned, at every store size), checks listing text against store limits, and updates the app website's screenshot gallery and copy, from one shot list. Say "update screenshots". App-specific settings live in the app repo's `distribution/assets.md`.
  - **URL**: `https://github.com/dyor/skills/tree/main/app-store-assets`

- **`bootstrap-kmp-template`**
  - **Description**: Bootstraps a new KMP project by cloning a specified GitHub template repository into a new directory, seeding it with core AI skills, stripping its git history, and initializing a fresh workspace.
  - **URL**: `https://github.com/dyor/skills/tree/main/bootstrap-kmp-template`

- **`build-appos`** (Mac only)
  - **Description**: Builds "Appos", one Dock app for Operator, Runner, Publisher and Tiny Projects. Operator's project list (with an icon per project) is on the left; Run / Publish open Runner or Publisher for that project on the right and close back to Operator. Includes the release card (dates per step, attempts, durations, Retry, history) following the release-naming convention. Each tool stays a standalone app too: each is split into a Kit library plus a thin app, and Appos links the Kits. Say "build Appos" or `/dyor-knowledge-base appos`.
  - **URL**: `https://github.com/dyor/skills/tree/main/build-appos`

- **`build-operator`** (Mac only)
  - **Description**: Builds "Operator", a keyboard-first macOS launcher for every project in a projects folder: git status on each row, open a coding-agent session / continue the last one / Finder / Terminal, and one reviewed GitHub button (Push on main, Merge → main on a branch, Pull when behind). Plain Swift package, no Xcode project; built as OperatorKit so Appos can use it. Say "build my Operator" or `/dyor-knowledge-base operator`.
  - **URL**: `https://github.com/dyor/skills/tree/main/build-operator`

- **`build-publisher`** (Mac only)
  - **Description**: Builds "Publisher", a macOS app for shipping to Google Play and the App Store/TestFlight without a terminal: pre-flight checks, safe version codes, one-click Build & Upload to internal, promote to closed/production, store-listing diff and upload, TestFlight and App Review, publish lock, a ready-to-publish gate, and the release-naming convention (`1.2 (6)` first attempt, `1.2.7 (7)` retry; `PUBLISHER_VERSION`, refuses already-approved iOS versions and offers Retry), every release step dated, releases grouped with their attempts, and a Releases history of how long each took. Bundles the tested fastlane/Ruby/shell scripts. Say `/dyor-knowledge-base publisher`.
  - **URL**: `https://github.com/dyor/skills/tree/main/build-publisher`

- **`build-runner`** (Mac only)
  - **Description**: Builds "Runner", a macOS app that builds and runs a KMP/Android/iOS app on a chosen phone, emulator, simulator or paired iPhone with one click and a live log, plus a fast iOS compile check, a build-time chart, and an optional Firebase-functions deploy gate before running on a device. Bundles the run scripts. Say `/dyor-knowledge-base runner`.
  - **URL**: `https://github.com/dyor/skills/tree/main/build-runner`

- **`build-tiny-projects`**
  - **Description**: Builds "Tiny Projects", a single-file, zero-dependency web page for a few projects and their ranked tasks (By Project and By Priority views, drag-to-swap, snooze), with an optional local JSON-file backend and a dependency-free MCP server so an agent can "add these to tiny projects", plus an optional TinyProjectsKit that opens it inside Appos. Say `/dyor-knowledge-base tiny-projects`.
  - **URL**: `https://github.com/dyor/skills/tree/main/build-tiny-projects`

- **`compose-migration-hints`**
  - **Description**: A collection of architectural, UI, and workflow guidelines learned from migrating to Android using Jetpack Compose, Room, Koin, and Maps.
  - **URL**: `https://github.com/dyor/skills/tree/main/compose-migration-hints`

- **`create-planning-skill`**
  - **Description**: Scaffolds a complete 6-part Planning Skill (Prompt, Agent, Guide, Calculator, Validation, Hints) inside `planning-skills/<name>/` for authoring a new chunk of orchestrated work. Enforces materializing project-specific plans OUTSIDE of `.skills/` (default `plans/<name>/`, user-configurable).
  - **URL**: `https://github.com/dyor/skills/tree/main/create-planning-skill`

- **`execute-and-report-journey`**
  - **Description**: Executes a Journey test, validates UI, captures screenshots, and maintains a live Markdown report of its progress with Before/After image comparisons.
  - **URL**: `https://github.com/dyor/skills/tree/main/execute-and-report-journey`

- **`free-storage`** (Mac only)
  - **Description**: Recovers disk space on a developer's Mac, where the space is in many medium-sized files (build folders, caches, simulators, old toolchains). Scans and reports first, clears only what can be rebuilt or downloaded again, backs up release files, and can automatically remove Kotlin/Native compilers no project uses when a new one is installed. Say "free up storage".
  - **URL**: `https://github.com/dyor/skills/tree/main/free-storage`

- **`generate-code-review`**
  - **Description**: Generates a comprehensive Markdown Change Review document by aggregating journey reports, grading contexts, key architectural decisions, and a pre-publishing checklist. Features optional Git integration and scope-based historical summaries.
  - **URL**: `https://github.com/dyor/skills/tree/main/generate-code-review`

- **`google-play-publishing`**
  - **Description**: How publishing and testing on Google Play behaves (internal/closed/production tracks, tester invites, why tracks can't be deleted and old builds must be kept current in one edit, API quirks, declarations like AD_ID and health), plus how to retry a Play rejection (`MAJOR.MINOR.BUILD (BUILD)`) and use the rejection email's screenshot, a TestFlight comparison and guidance for public beta copy. Learned shipping Golf Sparks.
  - **URL**: `https://github.com/dyor/skills/tree/main/google-play-publishing`

- **`implement-native-firebase-kmp`** (Experimental)
  - **Description**: Guides the implementation of Firebase in a KMP project using native platform SDKs (Android/iOS) via Interface Injection, avoiding third-party KMP wrappers. *Note: Experimental/untested.*
  - **URL**: `https://github.com/dyor/skills/tree/main/implement-native-firebase-kmp`

- **`import-skill`**
  - **Description**: Imports a remote skill (single or collection) into the local `.skills/imported-skills` folder using a Python script. Can also refresh all skills.
  - **URL**: `https://github.com/dyor/skills/tree/main/import-skill`

- **`journey-writing-skill`**
  - **Description**: Use this skill when you need to test or validate app behavior, write an Android Studio Journey, automate UI testing, or define user flow validation requirements.
  - **URL**: `https://github.com/dyor/skills/tree/main/journey-writing-skill`

- **`low-memory-mac-builds`** (Mac only)
  - **Description**: One heavy job at a time on an 8 GB Mac: Gradle and Xcode builds, uploads, the Android emulator and the iOS simulator don't overlap. Includes a read-only `preflight.sh` that says whether to start or wait, and a serial order for checking a change on Android and iOS.
  - **URL**: `https://github.com/dyor/skills/tree/main/low-memory-mac-builds`

- **`migration-workflow-directives`**
  - **Description**: Core directives for managing an autonomous migration project. Enforces a strict Test-Driven Development (TDD) loop, Autonomous Execution, and Zero Permission constraints.
  - **URL**: `https://github.com/dyor/skills/tree/main/migration-workflow-directives`

- **`render-mermaid-studio`**
  - **Description**: Renders ```mermaid diagrams inside Markdown (.md) files into crisp local PNGs inside a sibling `.mermaid/` folder so they render natively in Android Studio's Compose Markdown preview (with `file://` absolute paths, `sips` width scaling, clickable Full-Size PNG & `.mmd` source links, and `-->` comment escaping).
  - **URL**: `https://github.com/dyor/skills/tree/main/render-mermaid-studio`

- **`skills-repo-sync`**
  - **Description**: Author-side. Sets up your own GitHub skills repo for two-way sync across machines: a local clone, linked into `~/.agents/skills` (and Claude/Gemini) by the repo's `install.sh`, synced with plain git. Covers new machines, retiring and renaming skills.
  - **URL**: `https://github.com/dyor/skills/tree/main/skills-repo-sync`

- **`studio-skills-location`**
  - **Description**: Reference guide for where Android Studio (Quail 1+ and Rabbit 2+) places, discovers, and manages Agent Mode skills across Global and Project scopes (`.android-studio/skills` and `.agents/skills`), how catalog vs. custom skills work, and how to migrate from legacy pre-Quail directories (`.skills` and `.agent/skills`).
  - **URL**: `https://github.com/dyor/skills/tree/main/studio-skills-location`

- **`update-importable-skill`**
  - **Description**: A utility skill to programmatically update or bump the front-matter metadata (like version numbers) of existing SKILL.md files.
  - **URL**: `https://github.com/dyor/skills/tree/main/update-importable-skill`

### Planning Skills

- **`kmp-baseline`**
  - **Description**: A complex bundle of interconnected reusable blueprints to get from a template to a full-featured baseline app. Blueprints live in `planning-skills/kmp-baseline`, while customized project plans materialize outside `.skills/` (default `plans/kmp-baseline/`, user-configurable).
  - **URL**: `https://github.com/dyor/skills/tree/main/planning-skills/kmp-baseline`
  - **Constraint**: Skills associated with this planning skill are not to be installed individually - only install the entire collection of skills.

## Execution Protocol

1. **Search & Suggestion**:
   - If a skill has not been imported and it may be relevant to the current prompt, or if the user explicitly asks to search `dyor-knowledge-base`, refer to this skill.
   - Check if the required skill is already present in the local codebase (e.g., in `.skills/imported-skills/` or `.skills/planning-skills/`).

2. **Import Prompt**:
   - If a relevant skill is found here but is not imported, ask the user if they want to import the skill.

3. **Importing**:
   - If the user says yes, proceed to import it using `import-skill`.
   - **Bootstrap Check**: If `import-skill` is not already bootstrapped in the target codebase, you must first tell the user to bootstrap the `import-skill` skill as described in the README of the repo.
     - The bootstrap instructions are:
       > Please bootstrap the 'import-skill' into this codebase. Download the main skill blueprint from `https://raw.githubusercontent.com/dyor/skills/main/import-skill/SKILL.md` and save it directly to `.skills/import-skill/SKILL.md`. Then, download its required python script from `https://raw.githubusercontent.com/dyor/skills/main/import-skill/scripts/import_skill.py` and save it to `.skills/import-skill/scripts/import_skill.py`.
   - If `import-skill` is bootstrapped, use it to fetch the skill using the URLs listed above.

4. **Planning Skill Constraint**:
   - Remember that skills associated with a planning skill in the planning-skills/ directories must only be installed as a complete collection, not individually.
