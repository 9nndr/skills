---
name: web-scraping
description: "Smart web scraping with progressive fallback using YepAPI."
homepage: https://yepapi.com/skills/web-scraping
metadata:
  tags: [yepapi, scraping, web, extraction]
  requires:
    env: [YEP_API_KEY]
---

# Web Scraping Workflow

Smart scraping with progressive fallback using YepAPI endpoints.

## Endpoints Used

| Endpoint | Cost | Purpose |
|----------|------|---------|
| `POST /v1/scrape` | $0.01 | Basic scrape to markdown, HTML, or text |
| `POST /v1/scrape/js` | $0.02 | JavaScript-rendered page scrape (headless browser) |
| `POST /v1/scrape/stealth` | $0.03 | Anti-bot bypass with residential proxies |
| `POST /v1/scrape/ai-extract` | $0.03 | AI-powered data extraction (natural language) |

## Workflow

### Step 1: Basic Scrape

Try `POST /v1/scrape` first — fastest and cheapest.

```json
{
  "url": "https://example.com/page",
  "format": "markdown"
}
```

Returns: page content in markdown format (default).

### Step 2: JS Rendering Fallback

If content is empty or incomplete (JS-rendered site), fall back to `POST /v1/scrape/js`.

```json
{
  "url": "https://example.com/page",
  "format": "markdown",
  "waitFor": ".main-content"
}
```

Returns: fully rendered page content including JavaScript-loaded elements.

### Step 3: Stealth Mode Fallback

If blocked (403/captcha), fall back to `POST /v1/scrape/stealth`.

```json
{
  "url": "https://example.com/page",
  "format": "markdown"
}
```

Returns: page content via residential proxy, bypassing anti-bot measures.

### Step 4: AI Data Extraction

For structured data extraction, use `POST /v1/scrape/ai-extract`.

```json
{
  "url": "https://example.com/product",
  "prompt": "Extract the product name, price, and rating from this page"
}
```

Returns: structured data extracted by AI based on your natural language prompt.

## Rules

- Always try the cheapest method first: scrape ($0.01) → js ($0.02) → stealth ($0.03)
- Default format is `"markdown"` — best for AI consumption
- For AI extraction, write clear, specific prompts: "Extract the product name, price, and rating from this page"
- Use `waitFor` CSS selector for JS-heavy pages — e.g., `"waitFor": ".product-card"`
- Available formats: `"markdown"`, `"html"`, `"text"`

## Error Handling

- `NO_CREDITS` (402) — Tell the user to add credits at https://yepapi.com/dashboard
- `UPSTREAM_ERROR` (502) — Try the next fallback tier (scrape → js → stealth)
- `VALIDATION_ERROR` (400) — Check URL format; must include protocol (https://)
- `RATE_LIMITED` (429) — Wait and retry; respect the `Retry-After` header
