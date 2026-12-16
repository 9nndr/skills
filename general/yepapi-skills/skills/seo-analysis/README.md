# SEO Analysis Skill

> Teach your AI agent to score an entire site's SEO health, track Core Web Vitals, and generate a site-wide scorecard.

## Install

```bash
npx skills add YepAPI/skills --skill seo-analysis
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to perform site-wide SEO analysis across multiple pages — not just a single URL. It audits your homepage, key landing pages, and blog index, pulls Lighthouse scores for Core Web Vitals (LCP, FID, CLS), assesses backlink health, and compiles a site-wide scorecard with per-page grades, worst offenders, and quick wins.

## Key Features

- **Multi-Page Crawl Analysis ($0.03/page)** — Audits multiple pages across your site (homepage, landing pages, blog index) and scores each one 0-100 based on meta tags, heading hierarchy, image alt coverage, and internal link ratio
- **Core Web Vitals Tracking ($0.05)** — Pulls LCP, FID, and CLS via Lighthouse and flags anything outside Google's "good" thresholds so you catch performance regressions early
- **Site-Wide Scorecard** — Aggregates individual page scores into a site-wide average, highlights worst offenders, and surfaces the quick wins that will move the needle fastest
- **Backlink Profile Health ($0.03)** — Assesses domain authority, dofollow ratio, and referring domain count to give you a complete picture of your site's link profile
- **Trend Tracking** — Designed to be re-run monthly so you can compare scores over time and measure whether your SEO improvements are actually working

## Use Cases

- You run an agency and need automated weekly SEO reports for multiple client sites without manually crawling each one
- You are migrating a site to a new framework and want before-and-after SEO scorecards to make sure nothing broke in the move
- You are building an SEO dashboard product and need a reliable multi-page audit workflow to power it
- You want a site-wide view of SEO health, not just a single-page audit, so you can prioritize which pages need attention first

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
