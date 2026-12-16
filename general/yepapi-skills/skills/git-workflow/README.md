# Git Workflow Skill

> Keep your git history clean enough to actually be useful.

## Install

```bash
npx skills add YepAPI/skills --skill git-workflow
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to follow professional git conventions: conventional commit messages that enable automatic changelog generation, consistent branch naming for CI/CD integration, structured PR templates, squash merges to main, and semantic versioning for releases. The result is a git history that tells a clear story of how your project evolved.

## Key Features

- **Conventional Commits** — uses structured prefixes (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`) with imperative mood and 50-character subjects so commit history is scannable and changelog-ready
- **Branch Naming Convention** — follows `feat/feature-name`, `fix/bug-description`, `chore/task-name` patterns so branches are self-documenting and easy to filter in CI/CD pipelines
- **PR Templates** — structures pull requests with what changed, why it changed, how to test it, and screenshots, giving reviewers the context they need to review quickly
- **Squash Merge to Main** — keeps the main branch history clean with one commit per feature instead of dozens of WIP commits, while preserving full history in branches
- **Semantic Versioning** — tags releases following `v1.0.0` semver conventions so consumers of your code know exactly what to expect from each version bump

## Use Cases

- Setting up commit conventions on a new team project so everyone follows the same format
- Generating changelogs automatically from conventional commit messages for each release
- Configuring CI/CD pipelines that trigger different workflows based on branch naming patterns
- Creating PR templates that ensure every pull request includes testing instructions and context

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
