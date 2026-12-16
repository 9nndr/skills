---
name: search-engine
description: "Full-text search with Meilisearch/Typesense/Algolia, faceted filtering, and instant results."
homepage: https://yepapi.com/skills/search-engine
metadata:
  tags: [search, meilisearch, typesense, fulltext]
---

# Search Engine

## Rules

- Meilisearch for self-hosted: fast, typo-tolerant, zero-config — best for most projects
- Typesense for self-hosted with advanced features: geo-search, joins, analytics built in
- Algolia for managed: best DX and instant search widgets — but expensive at scale
- Index strategy: sync data on write (webhook or after-save hook), full reindex on schema change
- Searchable attributes: explicitly define which fields to search — don't index everything
- Ranking rules: relevance first, then custom ranking (popularity, date, featured) — configure per index
- Faceted filtering: define filterable attributes upfront — use for category, price range, status, tags
- Typo tolerance: enabled by default in Meilisearch/Typesense — set `minWordSizeForTypos` for short words
- Instant search: debounce input 200-300ms, show results in a dropdown — use `instantsearch.js` or custom hook
- Pagination: prefer `hitsPerPage` + `page` for simple pagination, or search-after cursor for infinite scroll
- Highlight matches: return highlighted snippets with `<mark>` tags — display in search results
- Keep search index in sync: use a background job or queue to handle reindexing — don't block user requests

## Avoid

- Using database LIKE queries for search — slow, no relevance ranking, no typo tolerance
- Indexing large text blobs without truncation — index summaries or first 500 chars
- Exposing admin API keys to the client — use search-only keys with rate limits
- Rebuilding the entire index on every document change — use partial updates
