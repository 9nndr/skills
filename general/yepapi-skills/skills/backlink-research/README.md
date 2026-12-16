# Backlink Research Skill

> Teach your AI agent to audit backlink profiles, analyze referring domains, and find link-building opportunities from competitor data.

## Install

```bash
npx skills add YepAPI/skills --skill backlink-research
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to perform a thorough backlink audit on any domain. It pulls aggregate backlink metrics, drills into referring domains with authority scores, retrieves individual backlinks with anchor text and link type, and compares link profiles across competitors to find high-probability outreach targets.

## Key Features

- **Backlink Summary ($0.03)** — Gets total backlinks, dofollow ratio, domain rank, and referring domain count for any domain — the cheapest call and the fastest way to assess link profile health
- **Referring Domain Analysis ($0.03)** — Lists all referring domains with authority metrics and dofollow/nofollow status, which is more actionable than raw backlinks for identifying link-building targets
- **Individual Backlink Details ($0.05)** — Returns every backlink with source URL, anchor text, link type, and page authority so you can audit anchor text diversity and spot toxic links
- **Competitor Link Intersection** — Runs referring domain analysis on multiple competitors to find domains that link to them but not to you — these are the highest-probability outreach targets
- **Smart Prioritization** — Filters results by dofollow status and sorts by domain authority so you always focus on the highest-value opportunities first

## Use Cases

- You are building a link-building outreach tool and need to find which high-authority domains link to your competitors but not to you
- You want to audit your own backlink profile for toxic or spammy links before they trigger a Google penalty
- You are preparing a link-building campaign and need a prioritized list of domains to reach out to, sorted by authority and relevance
- You are building an SEO dashboard that tracks backlink growth over time and alerts when you gain or lose significant referring domains

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
