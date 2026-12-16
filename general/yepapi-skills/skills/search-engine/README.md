# Search Engine Skill

> Teach your AI agent to build fast, typo-tolerant search with Meilisearch, Typesense, or Algolia — with faceted filtering and instant results

## Install

```bash
npx skills add YepAPI/skills --skill search-engine
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to implement production-quality full-text search — choosing between Meilisearch (self-hosted, zero-config), Typesense (advanced features like geo-search), and Algolia (managed, best DX). Your agent sets up proper index strategies, configures searchable attributes and ranking rules, builds faceted filtering, and creates instant search UIs with debounced input and highlighted results.

## Key Features

- **Search Engine Selection** — Meilisearch for self-hosted simplicity with typo tolerance out of the box, Typesense for geo-search and built-in analytics, Algolia for managed infrastructure with instant search widgets
- **Smart Indexing** — Explicit searchable attribute definitions instead of indexing everything, data sync on write via hooks or webhooks, full reindex on schema changes, and background jobs so indexing never blocks user requests
- **Faceted Filtering and Ranking** — Filterable attributes defined upfront for category, price range, status, and tags, with custom ranking rules that combine relevance with business signals like popularity, date, and featured status
- **Instant Search UI** — Debounced input (200-300ms), dropdown results with `<mark>` highlighted matches, pagination via `hitsPerPage` or cursor-based infinite scroll, and typo tolerance configured for short words
- **Security by Default** — Search-only API keys with rate limits exposed to the client, admin keys kept server-side, and partial index updates instead of full rebuilds on every document change

## Use Cases

- Adding product search to an e-commerce store with filters for category, price range, brand, and ratings
- Building a documentation site with instant search that handles typos and returns highlighted content snippets
- Creating marketplace search with faceted filtering for location, category, price, and availability
- Implementing autocomplete suggestions for a search bar that shows results as users type

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
