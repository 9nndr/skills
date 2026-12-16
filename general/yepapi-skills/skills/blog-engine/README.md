# Blog Engine Skill

> Ship an MDX-powered blog with RSS feeds, sitemaps, JSON-LD structured data, related posts, and SEO baked in from day one

## Install

```bash
npx skills add YepAPI/skills --skill blog-engine
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build a complete blog engine using MDX with Next.js. It covers MDX content files with a validated frontmatter schema, dynamic `[slug]` routing with static generation, RSS feed generation at `/rss.xml`, sitemap creation with `lastmod` dates, JSON-LD Article structured data on every post for rich snippets, tag-based related post matching, auto-generated table of contents from headings, and pagination with SEO-friendly prev/next links.

## Key Features

- **MDX Content Pipeline** — Blog posts as `.mdx` files in `content/blog/` with frontmatter (title, description, publishedAt, tags, image, author) and dynamic `[slug]` routing with static params generation
- **RSS Feed Generation** — Valid `feed.xml` at `/rss.xml` with title, description, pubDate, link, and guid for each post so readers can subscribe and aggregators can discover your content
- **JSON-LD Structured Data** — Article schema on every post with headline, datePublished, dateModified, author, image, and publisher for rich snippet eligibility in Google search results
- **Related Posts** — Automatic tag-based matching that finds posts sharing 2+ tags, with a fallback to most recent posts, displaying 3 related articles at the bottom of each post
- **Table of Contents** — Auto-generated from H2/H3 headings in MDX content, rendered as a sticky sidebar on desktop for easy navigation of long-form articles

## Use Cases

- Launching a company blog with SEO foundations, RSS, and structured data from the first post
- Building a developer blog with MDX support for code blocks, interactive components, and syntax highlighting
- Creating a knowledge base with categorized articles, search, and auto-generated navigation
- Shipping a changelog page with dated entries, RSS subscription, and structured release notes

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
