# Session Security Skill

> Your AI just stored the session token in localStorage — one XSS vulnerability and every active user session is stolen

## Install

```bash
npx skills add YepAPI/skills --skill session-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to handle sessions with proper cookie security, rotation, and timeouts. Without this, your AI stores tokens in localStorage (stolen by any XSS), skips session rotation on login (enabling session fixation), and creates sessions that never expire — meaning a stolen cookie grants permanent access to the account.

## Key Features

- **Secure Cookie Defaults** — Every session cookie set with HttpOnly, Secure, SameSite=Lax so scripts cannot read tokens and they are never sent cross-site
- **Session Rotation on Login** — Generates a new session ID after authentication, killing session fixation attacks where an attacker plants a known session ID
- **Idle + Absolute Timeouts** — 30-minute idle timeout and 24-hour absolute lifetime, so stolen sessions expire even if the attacker keeps them active
- **Session Fingerprinting** — Binds sessions to IP + User-Agent hash, invalidating sessions that suddenly appear from a different device or location
- **Server-Side Storage** — Session data lives in Redis or your database, never in the cookie itself, so users cannot tamper with their own session claims

## Use Cases

- AI stores a JWT in localStorage for a dashboard app — any XSS vulnerability lets an attacker exfiltrate every active user's token from their browser
- AI keeps the same session ID before and after login — an attacker who sets a session cookie via a subdomain now owns the authenticated session
- AI creates sessions without expiration — a session token leaked in a log file or browser extension grants access indefinitely
- AI builds auth that only checks tokens client-side — users modify their own JWT claims to escalate privileges

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
