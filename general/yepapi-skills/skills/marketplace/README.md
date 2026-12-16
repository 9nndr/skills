# Marketplace Skill

> Multi-vendor commerce with Stripe Connect — seller onboarding, platform commissions, escrow payments, and two-sided reviews

## Install

```bash
npx skills add YepAPI/skills --skill marketplace
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build a multi-vendor marketplace with Stripe Connect for seller payments, platform commission fees via `application_fee_amount`, escrow payment flows that hold funds until delivery, seller onboarding with KYC compliance, and two-sided buyer/seller reviews. It prevents the dangerous shortcuts: paying sellers from a single Stripe account (compliance nightmare), transferring funds immediately without escrow (fraud risk), and skipping seller verification.

## Key Features

- **Stripe Connect seller onboarding** — Creates Express connected accounts for each seller with automatic KYC verification, tax form collection, and bank account setup through Stripe's hosted onboarding flow
- **Platform commission fees** — Calculates and collects platform fees using `application_fee_amount` on every transaction so the platform takes its cut automatically before funds reach the seller
- **Escrow payment flow** — Captures payment on purchase but holds funds until the buyer confirms delivery or the dispute window passes, protecting both buyers and the platform from fraud
- **Seller dashboard** — Separate seller layout with sales analytics, order management, product CRUD, inventory tracking, and payout history so sellers can run their business from your platform
- **Two-sided reviews** — Buyers review sellers and sellers review buyers after each order, with aggregated star ratings using weighted averages for trust signals

## Use Cases

- You ask your AI to build a marketplace and it sets up the multi-vendor data model with separate seller profiles, per-seller product ownership, and orders linking buyers to sellers
- You prompt for seller payments and it integrates Stripe Connect Express with onboarding links, platform fees, and payout tracking instead of trying to split payments manually
- You ask for a checkout flow and it creates a Checkout Session with `application_fee_amount` and `transfer_data.destination` so the platform takes 10% and the seller gets the rest automatically
- You request a seller dashboard and it builds a separate layout with order management, product editing, sales charts, and a payout history that pulls from Stripe's transfer API

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
