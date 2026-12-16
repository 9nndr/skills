# AI Visibility Skill

> Teach your AI agent to check what ChatGPT and Gemini say about your brand, track AI sentiment, and find optimization opportunities.

## Install

```bash
npx skills add YepAPI/skills --skill ai-visibility
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to monitor how large language models perceive and recommend brands. It queries both ChatGPT and Gemini with branded and category queries, compares their responses for sentiment, accuracy, and competitor mentions, and generates a visibility report that highlights factual errors to correct, competitor threats, and content gaps that would improve AI citations.

## Key Features

- **ChatGPT Brand Check ($0.05)** — Queries ChatGPT to see what it says about your brand, including sentiment, factual accuracy, and whether it mentions competitors in your branded queries
- **Gemini Brand Check ($0.05)** — Queries Gemini with the same prompts so you can compare how different AI models perceive your brand — they often have different opinions and different data freshness
- **Multi-Query Testing** — Tests multiple query variations — brand name, "best [category]", "[brand] review", "[brand] alternatives" — to map the full picture of your AI presence across different user intents
- **Competitor Threat Detection** — Identifies when competitors are mentioned in your branded queries, which signals that AI models may be directing potential customers to alternatives
- **Actionable Optimization Report** — Surfaces factual errors you can correct (update website, Wikipedia, etc.), content gaps to fill, and competitor threats to counter

## Use Cases

- You want to know what happens when someone asks ChatGPT or Gemini about your product — are they getting accurate information, or are they being sent to a competitor?
- You are building an AI search optimization strategy and need to understand how your brand currently appears across different LLMs before you can improve it
- You are tracking a competitor's AI presence to see if they are showing up in category queries like "best project management tools" and you are not
- You are building a brand monitoring dashboard that tracks AI visibility alongside traditional search rankings, and you need an automated workflow for querying LLMs at scale

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
