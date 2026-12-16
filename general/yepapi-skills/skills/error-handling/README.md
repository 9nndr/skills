# Error Handling Skill

> Build apps that fail gracefully instead of crashing in your users' faces.

## Install

```bash
npx skills add YepAPI/skills --skill error-handling
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement structured error handling across your full stack. It covers custom error classes with error codes and HTTP status codes, React error boundaries for crash recovery, graceful degradation patterns, retry logic with exponential backoff for transient failures, and proper error logging with context so you can actually debug what went wrong.

## Key Features

- **Structured Error Types** — creates `AppError` classes with `code`, `statusCode`, and user-friendly messages so API consumers get consistent, machine-readable error responses
- **React Error Boundaries** — wraps components in error boundaries that show fallback UI and log the error instead of letting the entire page crash on a single component failure
- **Graceful Degradation** — when a feature fails, shows a helpful message and keeps the rest of the app running instead of rendering a white screen
- **Retry with Backoff** — automatically retries transient errors (network failures, 502s, 429s) with exponential backoff up to 3 attempts before surfacing the failure
- **Context-Rich Logging** — logs every error with user ID, request ID, timestamp, and error code so production debugging starts with answers instead of guesswork

## Use Cases

- Returning consistent, structured JSON error responses from your API with proper HTTP status codes
- Wrapping React components in error boundaries so a broken sidebar does not take down the entire dashboard
- Building fallback UIs that show cached data or placeholder content when a backend service is temporarily down
- Adding retry logic to third-party API calls that occasionally fail with 502 or timeout errors

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
