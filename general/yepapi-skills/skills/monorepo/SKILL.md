---
name: monorepo
description: "Turborepo monorepo — shared packages, build caching, pipeline config."
homepage: https://yepapi.com/skills/monorepo
metadata:
  tags: [monorepo, turborepo, workspaces, build]
---

# Monorepo

## Rules

- Turborepo for task orchestration — `turbo.json` defines the pipeline
- Workspaces in `package.json`: `"workspaces": ["apps/*", "packages/*"]`
- Shared packages in `packages/` — UI components, configs, types
- Apps in `apps/` — web, api, mobile, etc.
- Internal packages use `"main": "./src/index.ts"` — no build step needed
- `turbo.json` pipeline: define `dependsOn`, `outputs`, `cache`
- Shared tsconfig: `packages/config-typescript/` extended by all packages
- Shared ESLint config: `packages/config-eslint/`

## Avoid

- Importing between apps directly — use shared packages
- Different versions of the same dependency across packages — use `pnpm` overrides
- Missing `dependsOn` in turbo pipeline — causes stale builds
- Building internal packages — use TypeScript path aliases or `main: ./src/index.ts`
