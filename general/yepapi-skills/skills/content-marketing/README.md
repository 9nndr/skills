# Content Marketing Skill

> Teach your AI agent to build keyword-driven blog engines, wire up CMS workflows, and enforce SEO best practices on every post.

## Install

```bash
npx skills add YepAPI/skills --skill content-marketing
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to set up a complete content marketing system — from keyword research to CMS integration to editorial workflow. Every blog post starts with a target keyword validated by real search data, follows an SEO checklist (meta tags, heading structure, internal links, alt text), and moves through a draft-review-scheduled-published pipeline. It works with headless CMS platforms, file-based MDX setups, and database-backed systems.

## Key Features

- **Keyword-Driven Content Planning** — Every piece of content starts with a primary keyword validated through YepAPI keyword research for volume and difficulty, plus related long-tail variations from keyword suggestions
- **CMS Integration Patterns** — Supports headless CMS (Sanity, Contentful with ISR and webhooks), file-based MDX (frontmatter schema validation, dynamic routes), and database-backed setups (status enums, full-text search indexes)
- **SEO Checklist Enforcement** — Automatically applies per-post checks: meta title under 60 characters, meta description under 160 characters, exactly one H1, structured headings, internal links to 2-3 related posts, and alt text on every image
- **Editorial Calendar Management** — Maintains a content calendar with status tracking (draft, review, scheduled, published), publish dates, authors, and target keywords so nothing falls through the cracks
- **Content Mix Strategy** — Guides a balanced content mix of 60% informational (how-tos, guides), 30% commercial (comparisons, reviews), and 10% transactional (landing pages) to cover the full buyer journey

## Use Cases

- You are building a content-first SaaS and need a blog engine that is wired into keyword research from day one — no more publishing content nobody searches for
- You want to automate the tedious parts of content ops: generating content briefs from keyword data, validating SEO requirements before publish, and maintaining the editorial calendar
- You are setting up a Next.js or Astro blog with MDX and want the frontmatter schema, dynamic routing, and RSS feed generation done correctly from the start
- You are building an editorial workflow tool for an agency and need the backend logic for tracking content status, enforcing SEO checklists, and managing publish pipelines

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
