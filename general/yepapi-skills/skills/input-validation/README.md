# Input Validation Skill

> Your AI just accepted raw user input and passed it straight to the database — every field is an attack surface

## Install

```bash
npx skills add YepAPI/skills --skill input-validation
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to validate every piece of user input server-side using Zod schemas before it touches your database or business logic. Without this, your AI writes endpoints that trust whatever the client sends — leading to SQL injection, stored XSS, type confusion bugs, and mass assignment vulnerabilities where attackers can set their own role to "admin."

## Key Features

- **Zod Schemas at API Boundaries** — Every route handler validates input with strict schemas that reject unexpected fields, preventing mass assignment attacks
- **HTML Sanitization** — User-generated content is sanitized with DOMPurify before storage, blocking stored XSS attacks
- **Type Coercion** — Explicit type coercion with `z.coerce` so "42" becomes a validated number, not a string that breaks downstream logic
- **Field-Specific Errors** — Returns structured 400 errors with per-field messages so frontends can display useful feedback
- **Full Request Validation** — Validates path params, query strings, headers, and body — not just the request body

## Use Cases

- AI builds a user registration endpoint and accepts `{ role: "admin" }` in the body without strict schema validation — this skill ensures `.strict()` rejects unexpected fields
- AI renders user comments without sanitization, allowing `<script>` tags to execute in other users' browsers — this skill adds DOMPurify by default
- AI builds a search endpoint that passes the raw query string into a database query without length limits or type checks — this skill enforces `.max()` and type validation
- AI creates a file upload handler that trusts the client-sent Content-Type header — this skill validates actual content server-side

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
