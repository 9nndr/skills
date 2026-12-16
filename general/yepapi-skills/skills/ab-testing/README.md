# A/B Testing Skill

> Teach your AI agent to build production-grade experiments with deterministic variant splitting and statistical rigor

## Install

```bash
npx skills add YepAPI/skills --skill ab-testing
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to implement A/B testing infrastructure from scratch — hash-based variant assignment, experiment configuration, statistical significance calculations, and feature flag integration. Instead of guessing what works, your agent builds experiments that give you real data with proper sample sizes and confidence intervals.

## Key Features

- **Hash-Based Variant Assignment** — Deterministic user bucketing with `hash(userId + experimentId) % 100` so users always see the same variant across sessions, with no flickering or random drift
- **Statistical Significance Engine** — Built-in z-test calculations requiring 95% confidence (p < 0.05) before declaring winners, plus minimum sample size formulas to prevent premature decisions
- **Experiment Lifecycle Management** — Config-driven experiment definitions with status tracking, mutual exclusion layers to prevent conflicting experiments, and automatic cleanup of losing variants
- **Server-Side Assignment** — Variant assignment happens in middleware or API routes with cookie persistence, avoiding the client-side flicker that ruins user experience and skews results
- **Event Logging** — Structured tracking of every impression and conversion with `experiment_id`, `variant_id`, `user_id`, and `timestamp` for complete auditability

## Use Cases

- Testing different checkout flows to see which converts more paying customers
- Running headline and CTA experiments on landing pages to optimize signup rates
- Comparing pricing page layouts to find the configuration that maximizes revenue
- Testing onboarding variants to reduce drop-off and improve activation metrics

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
