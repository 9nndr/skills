# Funnel Analytics Skill

> Teach your AI agent to build conversion funnels with drop-off analysis, server-side event tracking, and cohort segmentation

## Install

```bash
npx skills add YepAPI/skills --skill funnel-analytics
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to implement conversion funnel tracking and visualization — ordered step modeling, server-side event capture, drop-off rate calculations, and cohort-based analysis. Your agent builds funnels that show exactly where users abandon your flow, segmented by device, channel, and plan, so you can fix the leaks that cost you revenue.

## Key Features

- **Ordered Funnel Step Modeling** — Define funnels as configurable step arrays with drop-off rate calculations per step, automatically flagging steps with greater than 20% abandonment as critical friction points
- **Server-Side Event Tracking** — Events are captured from API routes instead of the client, avoiding the 20-40% data loss caused by ad blockers and giving you accurate conversion numbers
- **Cohort-Based Segmentation** — Group users by signup week, acquisition channel, device type, or plan tier to compare funnel performance across segments and spot where specific audiences struggle
- **Time-Between-Steps Analysis** — Measure median time from each step to the next, with configurable conversion windows, so you can identify where users hesitate or get stuck
- **Funnel Visualization** — Horizontal funnel charts with percentage labels and bar widths proportional to remaining users, stored as raw events so you can re-slice without redeploying

## Use Cases

- Tracking your SaaS signup flow to find the exact step where trial users abandon registration
- Monitoring e-commerce checkout completion to identify which payment or shipping step loses the most buyers
- Measuring feature adoption funnels to see how many users discover, try, and regularly use a new feature
- Analyzing onboarding completion rates by acquisition channel to focus marketing spend on channels that convert

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
