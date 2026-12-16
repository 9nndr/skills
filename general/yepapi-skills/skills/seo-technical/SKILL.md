---
name: seo-technical
description: "Sitemaps, robots.txt, structured data, and meta tag patterns for Next.js."
homepage: https://yepapi.com/skills/seo-technical
metadata:
  tags: [seo, sitemap, structured-data, meta-tags]
---

# Technical SEO

## Rules

- Dynamic sitemap: `app/sitemap.ts` returning `MetadataRoute.Sitemap` — include all public pages with `lastModified`
- `robots.txt`: `app/robots.ts` — allow crawling of all public pages, block `/api/`, `/dashboard/`
- Structured data: JSON-LD via `<script type="application/ld+json">` in page components — Organization, Product, Article, FAQ schemas
- Meta tags via `generateMetadata()`: title (50-60 chars), description (150-160 chars), `openGraph`, `twitter`
- Canonical URLs: always set `alternates.canonical` to prevent duplicate content
- `next/image` with `alt` text for image SEO — descriptive, keyword-relevant
- Internal linking: link between related pages with descriptive anchor text
- Page speed: run Lighthouse (or YepAPI `POST /v1/seo/lighthouse`) — target 90+ on all categories

## Avoid

- Missing sitemap or robots.txt — search engines need them
- Duplicate title/description across pages — each page needs unique metadata
- `noindex` on pages you want ranked — audit regularly
- Client-side rendering for content pages — use Server Components for SEO-critical content
