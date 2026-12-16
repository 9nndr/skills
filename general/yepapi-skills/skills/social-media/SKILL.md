---
name: social-media
description: "Open Graph meta tags, Twitter cards, share buttons, social embed widgets, and social API patterns."
homepage: https://yepapi.com/skills/social-media
metadata:
  tags: [social, opengraph, twitter, sharing]
  requires:
    env: [YEP_API_KEY]
---

# Social Media

## Rules

- Open Graph tags on every page: `og:title`, `og:description`, `og:image` (1200x630px), `og:url`, `og:type`
- Twitter Card tags: `twitter:card` (summary_large_image), `twitter:title`, `twitter:description`, `twitter:image`
- Canonical URL in `og:url` — always absolute, never relative
- OG image: 1200x630px, <1MB, include text overlay for context — generate dynamically with `@vercel/og` or Satori
- Share buttons: native Web Share API first (`navigator.share`), fallback to intent URLs (`https://twitter.com/intent/tweet?url=`)
- Social preview testing: use YepAPI `POST /v1/web-scraping/scrape` to fetch and validate how a URL renders its meta tags
- Embed widgets: lazy-load third-party embeds (Twitter, YouTube, Instagram) — use intersection observer, never block initial render
- Structured data: add `article` schema for blog posts, `product` schema for products — enhances rich snippets in social previews

## Meta Tag Template

```html
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{description}" />
<meta property="og:image" content="{absoluteImageUrl}" />
<meta property="og:url" content="{canonicalUrl}" />
<meta property="og:type" content="website" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{title}" />
<meta name="twitter:description" content="{description}" />
<meta name="twitter:image" content="{absoluteImageUrl}" />
```

## Avoid

- Relative URLs in OG tags — social crawlers need absolute URLs
- Missing OG image — posts without images get 2-3x less engagement
- Blocking social crawlers in robots.txt — allow Twitterbot, facebookexternalhit
- Loading social embeds eagerly — they add 500KB+ per embed
