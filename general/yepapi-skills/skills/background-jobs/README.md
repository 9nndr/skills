# Background Jobs Skill

> Move slow work out of your API responses and into reliable queues.

## Install

```bash
npx skills add YepAPI/skills --skill background-jobs
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to offload slow operations to background queues using BullMQ (self-hosted Redis), Inngest (serverless), or Trigger.dev. It covers idempotent job design, exponential backoff retries, dead letter queues, concurrency limits, and priority-based queue separation so your API stays fast while heavy work runs reliably in the background.

## Key Features

- **Multiple Queue Backends** — supports BullMQ for self-hosted Redis queues, Inngest for event-driven serverless, and Trigger.dev for managed background jobs
- **Idempotent Job Design** — ensures every job is safe to retry without side effects like double charges or duplicate emails, using idempotency keys
- **Exponential Backoff & DLQ** — retries failed jobs with escalating delays (1s, 10s, 60s, 5min) and moves permanently failed jobs to a dead letter queue for investigation
- **Priority Queue Separation** — routes jobs to `critical` (payments), `default` (emails), and `low` (analytics) queues so important work always runs first
- **Concurrency Controls** — sets worker concurrency limits per queue to prevent database connection exhaustion and memory overload

## Use Cases

- Sending welcome emails after signup without making the user wait for delivery
- Processing uploaded images (resize, convert to WebP, strip EXIF) in the background
- Generating PDF reports or CSV exports that take several seconds to complete
- Delivering webhooks to third-party services with automatic retry on failure

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
