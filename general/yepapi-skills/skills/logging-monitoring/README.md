# Logging & Monitoring Skill

> Know what is happening in production before your users tell you.

## Install

```bash
npx skills add YepAPI/skills --skill logging-monitoring
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to set up structured logging with Pino, error tracking with Sentry, and observability with Axiom or Datadog. It covers request correlation IDs, proper log levels, health check endpoints, percentile-based alerting, and the practices that make debugging production issues fast instead of painful.

## Key Features

- **Structured JSON Logging** — uses Pino to output machine-parseable logs with `timestamp`, `level`, `message`, `requestId`, and `userId` fields instead of unstructured `console.log`
- **Sentry Error Tracking** — initializes Sentry early with user context and breadcrumbs so errors arrive with the full story, not just a stack trace
- **Request Correlation** — generates a UUID per request and passes it through all service calls so you can trace a single user action across your entire system
- **Percentile-Based Alerting** — monitors response times at p50, p95, and p99, and alerts on error rate spikes (not individual errors) to avoid alert fatigue
- **Health Check Endpoints** — adds a `GET /health` endpoint with database connectivity checks so your load balancer and uptime monitors know when something is wrong

## Use Cases

- Tracking down why a specific user's checkout keeps failing in production
- Tracing a slow API request across multiple backend services using a single request ID
- Setting up Sentry to alert your team when error rates spike above 5% in a 5-minute window
- Shipping structured logs to Axiom or Datadog with custom business metrics

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
