# Monorepo Skill

> Turborepo-powered monorepos — shared packages, build caching, and dependency management that actually scales

## Install

```bash
npx skills add YepAPI/skills --skill monorepo
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to structure and maintain Turborepo monorepos with proper workspace layouts, internal packages, shared configurations, and build pipelines. It prevents the mess that happens when AI generates monorepo code without understanding the architecture: duplicated utility code across apps, inconsistent dependency versions, missing `turbo.json` pipeline definitions that break caching, and shared packages that aren't properly configured for TypeScript and bundling.

## Key Features

- **Turborepo pipeline configuration** — defines `build`, `lint`, `test`, and `dev` tasks in `turbo.json` with correct `dependsOn` and `outputs` so caching works and tasks run in the right order
- **Workspace package layout** — organizes code into `apps/` for deployable applications and `packages/` for shared libraries with proper `package.json` workspace definitions and internal dependency references
- **Internal packages done right** — creates shared packages (UI components, utilities, TypeScript configs) with proper `exports` fields, TypeScript path aliases, and build configurations so they're consumed correctly across apps
- **Shared configuration packages** — centralizes ESLint, TypeScript, and Tailwind configs in `packages/config-*` so every app and package uses the same rules instead of maintaining separate config files that drift apart
- **Dependency consistency** — manages dependency versions across workspaces so you don't end up with one app on React 18 and another on React 19, or three different versions of Zod that cause type conflicts

## Use Cases

- You ask your AI to add a shared UI package and it creates `packages/ui` with proper `exports`, TypeScript config extending the shared base, and internal dependency references in the consuming apps instead of copy-pasting components between apps
- You prompt for a new API service and it scaffolds it in `apps/api` with the correct workspace references, `turbo.json` pipeline entries, and shared package imports instead of a standalone project that duplicates all your shared types
- You ask to share validation schemas between frontend and backend and it creates `packages/validators` with Zod schemas that both apps import instead of maintaining two copies of the same validation logic
- You request a build optimization and it configures Turborepo's remote caching and proper `outputs` in `turbo.json` so unchanged packages skip rebuilding entirely instead of a full rebuild on every CI run

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
