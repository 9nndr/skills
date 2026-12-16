# API Security Skill

> Your AI just set CORS to allow all origins — any website on the internet can now make authenticated requests to your API

## Install

```bash
npx skills add YepAPI/skills --skill api-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to lock down API endpoints with strict CORS policies, rate limiting, and payload validation. Without this, your AI sets `Access-Control-Allow-Origin: *` to "make it work," skips rate limiting entirely, and accepts unbounded request bodies — opening the door to cross-origin attacks, credential stuffing, and denial-of-service through oversized payloads.

## Key Features

- **Strict CORS Whitelist** — Only your exact domains can make cross-origin requests, preventing malicious sites from hitting your API with the user's cookies
- **Per-Endpoint Rate Limiting** — Auth endpoints get tight limits (5/min), reads get moderate limits (100/min), writes get strict limits (20/min), with proper 429 responses and Retry-After headers
- **Payload Size Limits** — 1MB default body limit enforced server-side, so attackers cannot crash your server with a 10GB POST request
- **API Key Rotation** — Support for active + previous key during rotation windows, with keys hashed in storage so a database breach does not expose raw keys
- **Content-Type Validation** — Reject requests where the Content-Type header does not match the actual payload, preventing content-type confusion attacks

## Use Cases

- AI builds an API and sets CORS to `*` during development, then ships it to production — any website can now read your API responses using the visitor's cookies
- AI creates a public search endpoint with no rate limiting — a bot makes 100,000 requests per minute, running up your database costs and crashing the service
- AI stores API keys as plaintext in the database — a SQL injection exposes every customer's API key in a single query
- AI accepts unlimited JSON body sizes — an attacker sends a 5GB payload that exhausts server memory

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
