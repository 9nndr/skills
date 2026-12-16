# Technical SEO Skill

> Get your Next.js site indexed and ranking — dynamic sitemaps, robots.txt, JSON-LD structured data, and Open Graph meta tags

## Install

```bash
npx skills add YepAPI/skills --skill seo-technical
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent the technical SEO fundamentals every public-facing Next.js site needs. It covers dynamic sitemap generation via `app/sitemap.ts`, `robots.txt` configuration that allows public pages and blocks `/api/` and `/dashboard/`, JSON-LD structured data for Organization, Product, Article, and FAQ schemas, `generateMetadata()` with optimized title/description lengths, canonical URLs, Open Graph and Twitter card meta tags, and image alt text best practices.

## Key Features

- **Dynamic Sitemap Generation** — `app/sitemap.ts` returning `MetadataRoute.Sitemap` with all public pages and `lastModified` dates so search engines discover your content
- **robots.txt Configuration** — `app/robots.ts` that allows crawling of public pages while blocking private routes like `/api/` and `/dashboard/` from indexing
- **JSON-LD Structured Data** — `<script type="application/ld+json">` in page components with Organization, Product, Article, and FAQ schemas for rich snippet eligibility
- **Optimized Meta Tags** — `generateMetadata()` with title (50-60 chars), description (150-160 chars), Open Graph images, and Twitter cards so every page looks great when shared
- **Canonical URLs** — `alternates.canonical` on every page to prevent duplicate content issues that dilute rankings

## Use Cases

- Setting up SEO foundations for any new public-facing website or blog before launch
- Adding structured data to blog posts so they qualify for rich snippets in search results
- Optimizing an e-commerce product catalog with Product schema, sitemaps, and canonical URLs
- Improving local business visibility with Organization schema, meta tags, and structured markup

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
