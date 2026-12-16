# Stripe Skill

> Payments that don't double-charge customers — webhook-first architecture, signature verification, and idempotency keys

## Install

```bash
npx skills add YepAPI/skills --skill stripe
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to integrate Stripe the way Stripe's own docs recommend — with server-side Checkout Sessions, webhook-driven fulfillment, and idempotency keys on every write. It prevents the dangerous patterns that AI-generated payment code loves to produce: calculating prices on the client, fulfilling orders on the success URL instead of waiting for the webhook, skipping signature verification on incoming events, and creating duplicate charges from retry logic without idempotency.

## Key Features

- **Webhook-first fulfillment** — processes payments, subscriptions, and refunds via verified webhook events instead of trusting the client-side redirect to the success URL, which can be faked or missed
- **Signature verification on every event** — validates `stripe-signature` headers with `stripe.webhooks.constructEvent()` so attackers can't send fake webhook payloads to your endpoint
- **Idempotency keys on mutations** — attaches idempotency keys to Checkout Session creation, subscription updates, and refunds so network retries don't create duplicate charges
- **Server-side price handling** — creates Checkout Sessions and Payment Intents on the server with prices from your Stripe dashboard or database, never from client-submitted values that users can tamper with
- **Subscription lifecycle management** — handles the full subscription flow including trials, upgrades, downgrades, cancellations, and failed payment retries through proper webhook event handling

## Use Cases

- You ask your AI to add payments and it creates a server-side Checkout Session with prices from Stripe instead of a client-side form that posts a user-submitted dollar amount
- You prompt for subscription billing and it sets up webhook handlers for `invoice.paid`, `invoice.payment_failed`, and `customer.subscription.deleted` instead of only checking status on page load
- You ask for a one-time purchase flow and it includes an idempotency key on the Checkout Session creation so refreshing the page doesn't create a second charge
- You request a webhook endpoint and it verifies the `stripe-signature` header before processing any event instead of blindly trusting the request body

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
