# Subscription Billing Skill

> Teach your AI agent to integrate Stripe subscriptions with proper webhook handling, plan changes, usage metering, and trial management

## Install

```bash
npx skills add YepAPI/skills --skill subscription-billing
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to build subscription billing on Stripe the right way — webhook-driven plan sync, proration-aware upgrades and downgrades, usage metering and reporting, trial period management, and payment failure handling. Your agent never builds custom recurring charge logic, instead using Stripe's Subscriptions API and Billing Portal while keeping your database in sync through webhooks.

## Key Features

- **Webhook-Driven Architecture** — Listens to `customer.subscription.created`, `updated`, `deleted`, `invoice.paid`, and `invoice.payment_failed` to keep your database in sync with Stripe as the source of truth, so plan status is never stale
- **Proration-Aware Plan Changes** — Upgrades and downgrades via `stripe.subscriptions.update()` with `proration_behavior: 'create_prorations'`, so users see fair billing amounts and are never confused by unexpected charges
- **Usage Metering** — Local usage aggregation reported to Stripe hourly or daily via `stripe.subscriptionItems.createUsageRecord()`, enabling usage-based pricing models for API calls, storage, seats, or any metered dimension
- **Trial and Conversion Flow** — Configurable trial periods with `trial_period_days`, reminder emails 3 days before trial ends, and clean conversion to paid subscriptions with Stripe handling the first charge automatically
- **Self-Service Billing Portal** — Stripe Billing Portal integration via `stripe.billingPortal.sessions.create()` for customer self-service plan management, payment method updates, and invoice history, so you do not have to build those screens yourself

## Use Cases

- Building SaaS billing where users can subscribe to a plan, upgrade or downgrade anytime, and see prorated charges reflected on their next invoice
- Implementing trial-to-paid conversion flows that automatically convert users after their trial expires and handle payment failures gracefully
- Adding usage-based billing for API products where customers are charged based on actual consumption tracked throughout the billing period
- Creating a plan management page where users can view their current plan, change it, update payment methods, and download past invoices

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
