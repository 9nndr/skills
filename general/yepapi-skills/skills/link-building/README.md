# Link Building Skill

> Teach your AI agent to find outreach targets, score domains by authority, track link campaigns, and steal competitor backlinks.

## Install

```bash
npx skills add YepAPI/skills --skill link-building
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to run a full link-building operation. It compares backlink profiles between your domain and competitors, finds domains linking to multiple competitors but not to you (highest-probability outreach targets), audits anchor text diversity to flag over-optimization, and even scaffolds an outreach tracking database so you can manage campaigns end to end.

## Key Features

- **Backlink Profile Comparison ($0.03)** — Runs backlink summary on your domain and competitors side by side, comparing total backlinks, dofollow ratio, and domain rank to see where you stand
- **Link Intersection Discovery ($0.03)** — Analyzes referring domains across 3-5 competitors to find domains that link to 2+ of them but not to you — these are your highest-conversion outreach targets
- **DR/DA Scoring and Filtering** — Prioritizes outreach to domains with DR 30+ and filters out spammy or irrelevant domains so you focus your time on links that actually move rankings
- **Anchor Text Audit ($0.05)** — Reviews anchor text diversity across your backlink profile and flags over-optimized anchors (more than 30% exact match), which can trigger Google penalties
- **Outreach Tracker Scaffolding** — Generates a database schema and tracking table for managing outreach campaigns with columns for target domain, contact email, status, domain rank, and follow-up dates

## Use Cases

- You are running a link-building campaign and need a prioritized list of outreach targets based on which domains already link to your competitors
- You want to audit your existing backlink profile for anchor text over-optimization before it becomes a problem
- You are building a link-building SaaS or outreach tool and need a backend workflow for discovering prospects, scoring them by authority, and tracking campaign status
- You are doing broken link building and need to find high-authority referring domains in your niche that you can approach with replacement content

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
