# Auth Security Skill

> Your AI just stored that password in plaintext — one database leak and every user account is compromised

## Install

```bash
npx skills add YepAPI/skills --skill auth-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement authentication that actually resists real-world attacks. Without this, your AI might hash passwords with SHA-256 (brute-forceable in seconds), skip rate limiting on login endpoints (enabling credential stuffing), or create password reset links that never expire. One breached database turns into full account takeover for every user.

## Key Features

- **bcrypt/argon2 Hashing** — Passwords hashed with cost factor 12+ so brute-forcing a single password takes years, not seconds
- **Brute Force Protection** — Exponential lockout after failed attempts with hard lock at 10 failures, stopping credential stuffing attacks cold
- **Secure Password Resets** — Cryptographically random, single-use tokens that expire in 1 hour, preventing token reuse and replay attacks
- **Generic Error Messages** — "Invalid email or password" on every failure, so attackers can't enumerate valid accounts
- **Rate Limited Endpoints** — Login attempts capped per IP and per account, blocking automated attacks while letting real users through

## Use Cases

- AI builds a login endpoint that returns "Email not found" vs "Wrong password" — attackers now know which emails are registered and can target those accounts
- AI creates a password reset flow with tokens that never expire — a leaked email from months ago still grants account access
- AI hashes passwords with `crypto.createHash('sha256')` — an attacker with a GPU cracks the entire user table in hours
- AI builds login without rate limiting — bot tries 10,000 common passwords against every account overnight

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
