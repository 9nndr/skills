# Image Optimization Skill

> Handle image uploads, resize and compress with sharp, serve via CDN, and use next/image with blur placeholders — all production-ready

## Install

```bash
npx skills add YepAPI/skills --skill image-optimization
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent the complete image pipeline from upload to delivery. It covers `next/image` patterns with blur placeholders and responsive `sizes`, server-side resizing with `sharp` to generate thumbnail/medium/full variants, presigned URL uploads to S3/R2/Supabase Storage, CDN delivery with proper cache headers, and file validation on both client and server. Your agent will never serve unresized originals or use raw `<img>` tags in Next.js.

## Key Features

- **next/image Best Practices** — Automatic optimization, lazy loading, responsive srcsets, `width`/`height` or `fill` mode to prevent layout shift, and `priority` for above-the-fold images
- **Blur Placeholders** — Generate `blurDataURL` at upload time with `plaiceholder` so images fade in smoothly instead of popping in from nothing
- **Server-Side Resize with sharp** — Create multiple image sizes (200px thumbnail, 800px medium, 1920px full) in WebP format on upload so you never serve a 5MB photo at 400px
- **Presigned URL Uploads** — Direct-to-storage uploads via presigned URLs for S3, Cloudflare R2, or Supabase Storage so large files bypass your server
- **CDN Delivery** — Store originals in object storage and serve through CloudFront or Cloudflare with cache headers for fast global delivery

## Use Cases

- Building a user avatar upload flow with crop, resize, and CDN-served thumbnails
- Handling product image uploads for an e-commerce store with multiple size variants
- Creating a blog CMS where authors upload and manage hero images with automatic optimization
- Shipping a gallery or portfolio app with responsive images, lazy loading, and blur-up transitions

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
