# Deployment Skill

> Go from localhost to production URL with zero-downtime deploys.

## Install

```bash
npx skills add YepAPI/skills --skill deployment
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to deploy applications to Vercel, Railway, or Fly.io with proper environment variable management, health check endpoints, preview deployments for every PR, one-click rollback strategies, and CI/CD pipelines that never skip tests. It covers everything from first deploy to custom domain setup with auto-provisioned SSL.

## Key Features

- **Environment Variable Management** — uses `.env.local` for development and platform env vars for production, with strict rules against committing `.env` files to git
- **Health Check Endpoints** — adds a `GET /api/health` route returning `{ status: "ok" }` so load balancers, uptime monitors, and deployment platforms can verify your app is running
- **Preview Deployments** — configures every PR to get its own preview URL (Vercel, Netlify, Railway) so reviewers can test changes in a real environment before merging
- **Rollback Strategy** — keeps previous deployments ready for instant rollback so a bad deploy can be reverted in seconds instead of requiring a hotfix and redeploy
- **CI/CD Pipeline** — enforces that tests must pass before any deploy goes live, with structured JSON logging for production and human-readable output for development

## Use Cases

- Deploying your first production app with proper env vars, health checks, and a custom domain
- Setting up a CI/CD pipeline that runs tests, builds, and deploys on every push to main
- Configuring preview deployments so your team can test PR changes on a real URL before merging
- Rolling back a broken production deploy to the previous working version in under a minute

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
