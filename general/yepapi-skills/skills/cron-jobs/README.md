# Cron Jobs Skill

> Schedule reliable background tasks with Vercel Cron, Inngest, or node-cron — with auth, idempotency, and error handling baked in

## Install

```bash
npx skills add YepAPI/skills --skill cron-jobs
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build scheduled tasks that run reliably in production. It covers Vercel Cron configuration with `vercel.json`, Inngest for complex scheduling workflows, and `node-cron` for self-hosted servers. Your agent will secure cron endpoints with bearer token auth, build idempotent handlers that survive double-fires, offload long-running tasks to queues, and log every run with proper error handling.

## Key Features

- **Vercel Cron Setup** — Configure `vercel.json` cron entries with path and schedule, paired with authenticated route handlers that verify `CRON_SECRET`
- **Inngest Integration** — Use Inngest for complex scheduling with durable functions, retries, and fan-out patterns that go beyond simple crontab
- **Idempotent Handlers** — Every cron job checks if work was already done before proceeding, because cron triggers can fire twice
- **Timeout Awareness** — Patterns for staying within Vercel's 10s/60s function limits by offloading heavy work to queues
- **Structured Logging** — Log every run with start time, end time, success/failure, and items processed for easy debugging and monitoring

## Use Cases

- Generating and emailing daily reports every morning at 9am UTC
- Syncing data between your database and a third-party API every 5 minutes
- Running weekly cleanup tasks that purge expired sessions, orphan records, or temp files
- Sending scheduled notifications like weekly digests or subscription renewal reminders

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
