# Security Headers Skill

> Your AI shipped a production app with zero security headers — it can be clickjacked, MIME-sniffed, and framed by any site on the internet

## Install

```bash
npx skills add YepAPI/skills --skill security-headers
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to add the full suite of HTTP security headers that protect against clickjacking, MIME-sniffing, SSL stripping, and unauthorized feature access. Without this, your AI deploys apps with no HSTS (allowing man-in-the-middle downgrades to HTTP), no X-Frame-Options (allowing your app to be embedded in a malicious iframe for clickjacking), and no Permissions-Policy (granting every third-party script access to the user's camera and microphone).

## Key Features

- **helmet.js Integration** — One-line middleware that sets secure defaults for all critical headers in Express and Fastify apps
- **HSTS with Preload** — Forces HTTPS for one full year including subdomains, and preload registration prevents even the first request from being unencrypted
- **Clickjacking Protection** — X-Frame-Options: DENY and CSP frame-ancestors block your app from being embedded in malicious iframes that trick users into clicking hidden buttons
- **Next.js Header Config** — Framework-specific configuration since Express middleware does not apply in Next.js — provides the exact `next.config.js` headers setup
- **Permissions-Policy** — Disables camera, microphone, and geolocation by default so third-party scripts embedded on your pages cannot access user devices

## Use Cases

- AI deploys a banking dashboard without HSTS — an attacker on the same Wi-Fi network performs SSL stripping, downgrading the connection to HTTP and intercepting credentials
- AI builds a SaaS app without X-Frame-Options — an attacker embeds the app in a transparent iframe, tricks the user into clicking "Delete Account" while they think they are clicking a game button
- AI ships a Next.js app without configuring headers in `next.config.js` — assumes Express-style middleware handles it, but no security headers are sent at all
- AI includes a third-party analytics script without Permissions-Policy — the script requests camera and microphone access, which the browser grants because no policy restricts it

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
