# Financial Planning Skill

> Teach your AI agent to build revenue dashboards with MRR/ARR calculations, burn rate tracking, and scenario-based financial projections

## Install

```bash
npx skills add YepAPI/skills --skill financial-planning
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to build financial tools that founders and finance teams actually need — MRR and ARR calculations with waterfall component breakdowns (new, expansion, contraction, churn, reactivation), burn rate tracking with runway projections, and 3-scenario financial models. Your agent stores all money as integer cents, uses proper SQL schemas for revenue events, and builds dashboards that update daily with real subscription data.

## Key Features

- **MRR/ARR Waterfall** — Calculates Monthly Recurring Revenue from active subscriptions with full component breakdown (new MRR, expansion from upgrades, contraction from downgrades, churn from cancellations, reactivation), displayed as a waterfall chart so you see exactly why revenue changed
- **Burn Rate and Runway** — Tracks monthly cash burn with automatic runway calculation in months at current burn rate, giving founders and investors a clear picture of how long the money lasts
- **Revenue Dashboard** — Displays MRR, ARR, month-over-month growth rate, net revenue retention, and total customers with configurable date ranges (default last 12 months, day-level for recent activity, monthly for trends)
- **3-Scenario Financial Projections** — Conservative, base, and optimistic models that vary growth rate and churn rate to project 12-24 months of revenue, so you can plan around uncertainty instead of a single guess
- **Currency Safety** — All amounts stored as integer cents with `Intl.NumberFormat` for display, eliminating floating-point rounding errors that silently corrupt financial data

## Use Cases

- Building an investor dashboard that shows MRR growth, ARR, burn rate, and runway alongside cohort retention data
- Creating internal finance tools for your startup that track where revenue is growing and where it is leaking month over month
- Designing a startup runway calculator that models different scenarios based on varying growth and churn assumptions
- Adding budget planning features to a SaaS app where teams can project costs, revenue targets, and headcount against actuals

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
