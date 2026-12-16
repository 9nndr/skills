# Web Scraping Skill

> Teach your AI agent to scrape any website with a smart fallback chain — basic, JS-rendered, stealth, and AI-powered extraction.

## Install

```bash
npx skills add YepAPI/skills --skill web-scraping
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to scrape web pages using a progressive fallback strategy that starts cheap and escalates only when needed. It begins with a basic scrape at $0.01, falls back to JavaScript rendering for SPAs, uses stealth mode with residential proxies for anti-bot sites, and can extract structured data with natural language prompts using AI extraction.

## Key Features

- **Basic Scrape ($0.01)** — Fastest and cheapest option, returns page content as markdown, HTML, or plain text — works for most static sites and blogs
- **JS Rendering Fallback ($0.02)** — Uses a headless browser to render JavaScript-heavy pages, with support for `waitFor` CSS selectors so you can target specific elements before capturing content
- **Stealth Mode ($0.03)** — Routes through residential proxies to bypass anti-bot measures, CAPTCHAs, and IP blocking on heavily protected sites
- **AI Data Extraction ($0.03)** — Extracts structured data from any page using natural language prompts like "Extract the product name, price, and rating" — no CSS selectors or XPath needed
- **Progressive Cost Optimization** — The agent always tries the cheapest method first and only escalates when it detects empty content or blocking, so you never overpay for a simple scrape

## Use Cases

- You are building a price monitoring tool and need to scrape product pages across multiple retailers, some with heavy JavaScript and anti-bot protection
- You are building a lead generation tool that pulls contact info and company details from business websites
- You want to aggregate content from multiple sources — news sites, job boards, real estate listings — into a single feed for your app
- You need to extract structured data from pages with inconsistent layouts and would rather describe what you want in plain English than write brittle CSS selectors

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
