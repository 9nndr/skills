# Error Security Skill

> Your AI just returned the full stack trace and database query in the error response — attackers now know your table structure and file paths

## Install

```bash
npx skills add YepAPI/skills --skill error-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to handle errors safely so production responses never leak internal details. Without this, your AI returns raw error messages containing database query syntax, table names, file system paths, and full stack traces — giving attackers a blueprint of your internal architecture and making SQL injection, path traversal, and targeted attacks dramatically easier.

## Key Features

- **Safe Production Responses** — Generic error messages with unique error IDs so users can report issues without seeing internal details
- **Correlation ID Logging** — Every error logged server-side with the same ID returned to the client, making production debugging fast without leaking info
- **Environment-Aware Detail** — Full stack traces in development for fast debugging, safe generic messages in production for security
- **Global Error Handlers** — Catch-all middleware that ensures no unhandled error ever reaches the client as a raw stack trace
- **Proper Status Codes** — Returns 400, 401, 403, 404, and 500 appropriately instead of sending 500 for everything, so clients can handle errors correctly

## Use Cases

- AI returns `err.message` from a Prisma error — the response includes the full SQL query with table and column names, telling attackers exactly how to craft an injection
- AI deploys without a global error handler — an unhandled promise rejection returns the complete Node.js stack trace including file paths and dependency versions
- AI catches errors but logs nothing — when users report "something went wrong," developers have no way to find what happened in the logs
- AI returns `{ error: "User not found" }` vs `{ error: "Invalid password" }` on login — attackers enumerate valid accounts by checking which error they get

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
