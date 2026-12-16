# Skills library

مكتبة مهارات جاهزة للاستخدام في أي تطبيق أو مشروع، متجمعة من جيت هاب في مكان واحد.

A working library of agent skills (SKILL.md packs) for building apps and software: Android and Kotlin, iOS and Swift, Flutter, web, backend, design, testing, release and CI, data and ML, security, game dev, desktop, and a directory of public APIs. Every pack here is a copy of a public GitHub repo, kept so a build can start from existing guidance instead of from scratch.

- **Core UI entries:** [UI/UX Pro Max](design/nextlevelbuilder-ui-ux-pro-max-skill) is copied here and the [Magic MCP server](https://github.com/21st-dev/magic-mcp) from 21st.dev is linked; INDEX.md lists both at the top.
- **Start at [INDEX.md](INDEX.md).** [CONTRIBUTING.md](CONTRIBUTING.md) explains how an entry is added and how to continue the catalogue from `catalog.tsv`. It lists every pack with its source, licence and when to use it, plus a "pick by task" table.
- 514 packs are copied into this repo, each with its own LICENSE. 125 files carry redacted example credentials, listed in [LOCAL-CHANGES.md](LOCAL-CHANGES.md).
- 82 more are linked in INDEX.md only, because their licence does not allow copying or the repo is too big.

## Before you run anything from here

This is a reference catalogue, not a trusted source. A pack is here because its licence allows a copy and its content looked real, not because anyone audited its scripts, hooks or install steps. Read a pack before you run its code, pin the version you actually use, and check upstream changes before updating.

## Layout

```
android/    Kotlin, Jetpack Compose, Gradle, Android release
ios/        SwiftUI, UIKit, SwiftData, macOS apps
flutter/    Flutter and Dart
web/        React, Next.js, TypeScript, motion, front end performance
languages/  Python, Node, Rust, Go, Java, PHP, C and C++
databases/  SQL design and audits, vector search
devops/     Terraform, Kubernetes, cloud CLIs, CI/CD, FinOps
integrations/ payments, email, auth, image, video, audio
backend/    Supabase, databases, services, Kubernetes
design/     UI/UX and diagram design systems
testing/    Playwright, QA process, accessibility testing
release-ci/ App Store, Google Play, GitHub Actions
mcp/        MCP servers, directories, Stitch and Microsoft packs
data-ml/    data analysis, ML, quant research
apis/       public API directories, free tiers, OpenAPI to agent skills
security/   pentest, bug bounty, framework mapping
gamedev/    Godot, Unity, Unreal craft skills
desktop/    Tauri and Electron
general/    planning, review, context engineering
sources.tsv area, repo, vendored or linked, licence, pinned commit
catalog.tsv one row per entry: area, mode, source, licence, size, what, when, why
build-index.py  regenerates INDEX.md from catalog.tsv
LOCAL-CHANGES.md  the seven files whose example credentials were redacted
sync.sh     refresh the copies from upstream
```

Folder names are `<owner>-<repo>` from GitHub, lowercased.

## Using a pack

Copy the skill folder you need into the project, then point your tool at it:

```
.claude/skills/<skill-name>/SKILL.md     # Claude Code
.agents/skills/<skill-name>/SKILL.md     # Codex, Cursor, Copilot and other Agent Skills readers
```

Copy the single skill, not the whole pack, unless the pack's README says otherwise. Several packs keep skills one level down (`skills/`, `.github/skills/`, `plugins/<plugin>/skills/`).

## Licences

Each copied pack keeps its own LICENSE and copyright. Nothing here relicenses anyone's work: MIT and Apache-2.0 packs are copied as they are, and packs with a custom, GPL or missing licence are linked in INDEX.md instead. If you reuse a pack in something you ship, follow its licence.

## Provenance and refreshing

Started Dec 11, 2026. `sources.tsv` records the commit each copy came from, so a diff against upstream is always possible. To refresh:

```
./sync.sh
```

It re-clones every vendored row of `sources.tsv` at the latest commit, drops `.git`, prunes files over 2 MB, and prints the linked-only rows so they can be checked by hand. Review the diff before committing: upstream packs change.

## Related

The two design skills that started this collection (apple-design-skill, ui-ux-pro-max-skill) are copied here under `design/`.
