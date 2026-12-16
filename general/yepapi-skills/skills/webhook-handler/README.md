# Webhook Handler Skill

> Receive, verify, and process webhooks from Stripe, GitHub, and any provider without missing events or duplicating work

## Install

```bash
npx skills add YepAPI/skills --skill webhook-handler
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build production-grade webhook endpoints that securely receive events from third-party services. It covers signature verification for Stripe, GitHub, and Svix, idempotency with event ID deduplication to handle at-least-once delivery, fast 200 responses with background processing for heavy work, and type-safe event dispatching with switch statements.

## Key Features

- **Signature Verification** — Validate webhook authenticity using Stripe's `constructEvent()`, GitHub's HMAC-SHA256, or Svix's `wh.verify()` to reject tampered payloads
- **Idempotency** — Store processed event IDs and skip duplicates, because webhooks are delivered at-least-once and retries are guaranteed
- **Fast Response, Background Processing** — Return 200 immediately and offload heavy work to background jobs so the sender never times out
- **Type-Safe Event Dispatch** — Switch on event types with typed payloads so you handle `checkout.session.completed` differently from `invoice.payment_failed`
- **Raw Body Handling** — Properly access the raw request body for signature verification using `request.text()` or disabled body parsing on webhook routes

## Use Cases

- Processing Stripe payment events like checkout completions, subscription changes, and failed invoices
- Receiving GitHub webhook notifications for pushes, PR events, and deployment status changes
- Building event-driven integrations where third-party services push data to your app
- Wiring up CI/CD notifications that trigger deployments, Slack messages, or database updates

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
