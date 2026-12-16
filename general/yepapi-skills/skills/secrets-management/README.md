# Secrets Management Skill

> Your AI just hardcoded the Stripe secret key in the source file — push to GitHub and bots steal it within minutes

## Install

```bash
npx skills add YepAPI/skills --skill secrets-management
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to handle API keys, database URLs, and tokens safely so they never end up in source code or version control. Without this, your AI hardcodes secrets in files, commits `.env` to git, or puts server-side keys in `NEXT_PUBLIC_` variables — exposing your Stripe keys, database credentials, and JWT secrets to anyone who views your repo or inspects the client bundle.

## Key Features

- **Gitignore by Default** — Every project starts with `.env` in `.gitignore` before any secrets are added, preventing accidental commits
- **Platform Env Vars** — Secrets stored in Vercel/Railway/Fly.io environment settings, never in code or config files that get committed
- **Client/Server Separation** — Only variables explicitly prefixed with `NEXT_PUBLIC_` or `VITE_` are exposed to the browser, preventing server secrets from leaking into client bundles
- **CI Secret Scanning** — Gitleaks or TruffleHog runs on every PR to catch leaked secrets before they reach the main branch
- **Startup Validation** — Required env vars validated at boot time so missing secrets cause immediate, clear errors instead of silent runtime failures

## Use Cases

- AI creates a Stripe integration and writes `const key = "sk_live_abc123"` directly in the file — bots that scan public GitHub repos find and abuse the key within minutes
- AI puts `DATABASE_URL` in a `NEXT_PUBLIC_` variable for a server component — the full database connection string including password is visible in the browser bundle
- AI commits a `.env` file with production secrets — even after removing it in the next commit, the secrets remain in git history forever
- AI builds a project without `.env.example` — new developers cannot set up the project without asking teammates to share secrets over Slack

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
