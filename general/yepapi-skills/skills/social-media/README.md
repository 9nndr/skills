# Social Media Skill

> Teach your AI agent to set up Open Graph tags, generate dynamic share cards, build share buttons, and validate social previews.

## Install

```bash
npx skills add YepAPI/skills --skill social-media
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent to handle everything related to how your site appears when shared on social platforms. It sets up Open Graph and Twitter Card meta tags, generates dynamic OG images, implements share buttons with Web Share API and fallbacks, lazy-loads social embeds for performance, and uses YepAPI's scraping endpoint to validate how a URL actually renders its social previews.

## Key Features

- **Open Graph and Twitter Card Setup** — Generates complete meta tag templates with `og:title`, `og:description`, `og:image` (1200x630px), `og:url`, `og:type`, and matching Twitter Card tags so your pages look polished everywhere they are shared
- **Dynamic OG Image Generation** — Sets up dynamic OG image generation using `@vercel/og` or Satori with text overlays, so every page gets a unique, branded share card instead of a generic fallback
- **Social Preview Validation** — Uses YepAPI's scrape endpoint ($0.01) to fetch and validate how a URL actually renders its meta tags, catching issues like relative URLs, missing images, or blocked crawlers before they go live
- **Share Button Implementation** — Implements native Web Share API with `navigator.share` first, falling back to platform-specific intent URLs for Twitter, Facebook, and LinkedIn for maximum compatibility
- **Performance-Safe Social Embeds** — Lazy-loads third-party embeds (Twitter, YouTube, Instagram) using Intersection Observer so they never block initial page render or add 500KB+ to your initial load

## Use Cases

- You are building a SaaS marketing site and want every page to have proper OG tags and a branded share card so links look professional when shared on Slack, Twitter, or LinkedIn
- You are debugging why your link previews look wrong on social platforms and need a way to programmatically validate what crawlers actually see when they fetch your meta tags
- You are building a social media management tool and need to scrape URLs to show link preview cards, validate OG tags, and display how content will appear before it is posted
- You are adding share buttons to a blog or content site and want the Web Share API on mobile with graceful fallbacks to platform-specific share URLs on desktop

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right YepAPI endpoints, cost-efficient workflows, and best practices.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
