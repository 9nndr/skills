# E-Commerce Skill

> Cart, checkout, and order management that handles real-world edge cases — persistent cart state, server-side pricing, inventory checks, and webhook-driven order lifecycle

## Install

```bash
npx skills add YepAPI/skills --skill e-commerce
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build e-commerce features with a Zustand cart that persists across page refreshes, product variants modeled as separate SKUs, Stripe Checkout for payments with server-side price resolution, inventory checks before purchase using database transactions, and a proper order lifecycle driven by webhook events. It prevents the catastrophic e-commerce mistakes: prices sent from the client, cart state lost on refresh, inventory overselling, and orders marked as paid based on a client redirect.

## Key Features

- **Persistent cart with Zustand** — Cart state stored in a Zustand store with `localStorage` persistence so items survive page refreshes, tab closures, and browser restarts
- **Product variant architecture** — Models size, color, and other variants as separate SKUs with their own price, inventory count, and images under a shared parent product
- **Server-side Stripe Checkout** — Creates Checkout Sessions on the server with prices from the database, never from client-submitted values that users can tamper with
- **Inventory race condition protection** — Checks and decrements stock inside a database transaction at checkout time so two simultaneous buyers can't purchase the last item
- **Webhook-driven order lifecycle** — Transitions orders through `pending` to `paid` to `shipped` to `delivered` based on Stripe webhook events and shipping API callbacks, not client-side actions

## Use Cases

- You ask your AI to build a product page and it creates a variant selector for size/color that updates price, image, and stock availability per variant
- You prompt for a shopping cart and it builds a Zustand store with `localStorage` persistence, quantity updates, and a total calculator using integer cents
- You ask for checkout and it creates a server-side Stripe Checkout Session that resolves prices from the database and checks inventory in a transaction before creating the session
- You request an order history page and it shows order status driven by webhook events with a clear lifecycle from pending through delivered

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
