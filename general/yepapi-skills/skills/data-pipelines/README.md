# Data Pipelines Skill

> Teach your AI agent to build reliable ETL workflows, queue-based processing, and scheduled batch jobs with Inngest and BullMQ

## Install

```bash
npx skills add YepAPI/skills --skill data-pipelines
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to build data pipelines that actually hold up in production — event-driven workflows with Inngest, Redis-backed queues with BullMQ, proper ETL patterns with separate extract-transform-load steps, and cron scheduling with idempotent execution. Your agent builds pipelines with retry logic, dead letter queues, backpressure controls, and graceful shutdown handling so jobs finish cleanly.

## Key Features

- **Queue Integration** — Inngest for serverless event-driven pipelines with built-in retries and scheduling, BullMQ for self-hosted Redis-backed queues with delayed jobs, priorities, rate limiting, and concurrency control
- **ETL Workflow Pattern** — Clean separation of Extract (fetch from source), Transform (validate, clean, reshape), and Load (write to destination) as individual functions with schema validation at each boundary
- **Reliable Batch Processing** — Large datasets chunked into 100-1000 item batches processed in parallel with concurrency limits, backpressure to prevent overwhelming downstream services, and dead letter queues for failed jobs
- **Idempotent Execution** — Every pipeline step safe to retry using unique job IDs and upserts instead of inserts, with distributed locks for cron jobs to prevent duplicate execution across multiple instances
- **Production Observability** — Structured logging of `jobId`, `step`, `duration`, and `status` for every pipeline run, success rate and p95 latency tracking, alerting after N consecutive failures, and graceful SIGTERM handling

## Use Cases

- Generating daily or weekly reports by extracting data from your database, transforming it into summaries, and delivering via email or dashboard
- Processing incoming webhook events from third-party services through a queue so spikes never overwhelm your app
- Syncing data between services — pulling records from one API, transforming the format, and loading into your database or search index
- Running bulk import jobs that process thousands of CSV rows with progress tracking, error handling, and retry logic

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
