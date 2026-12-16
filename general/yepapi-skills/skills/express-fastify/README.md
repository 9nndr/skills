# Express & Fastify Skill

> Production-grade Node.js servers — proper middleware, async error handling, validation, and plugin architecture

## Install

```bash
npx skills add YepAPI/skills --skill express-fastify
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build Express.js and Fastify servers that are structured for production, not just a demo. It enforces proper async error handling, Zod-based input validation, modular route organization, and the Fastify plugin system. Without this skill, AI agents generate single-file servers with unhandled promise rejections, no input validation, and route handlers that mix validation, business logic, and database calls into one giant function.

## Key Features

- **Async error handling that works** — wraps async route handlers properly and uses centralized error middleware so unhandled rejections return structured error responses instead of crashing the server or hanging the request
- **Zod validation middleware** — validates request bodies, query strings, and path parameters with Zod schemas at the middleware layer so invalid data never reaches your route handler
- **Modular route organization** — splits routes into separate files grouped by resource or domain (`routes/users.ts`, `routes/posts.ts`) with proper router mounting instead of a single `app.ts` with hundreds of route definitions
- **Fastify plugin architecture** — uses Fastify's `register()` and encapsulation model for plugins, decorators, and hooks instead of treating Fastify like Express with `app.use()` bolted on top
- **Graceful shutdown and health checks** — includes `SIGTERM`/`SIGINT` handlers that drain connections before exiting and `/health` endpoints for load balancers instead of servers that drop in-flight requests on deploy

## Use Cases

- You ask your AI to build a REST API and it creates modular route files with Zod validation middleware and centralized error handling instead of a single file with inline `try/catch` blocks and `res.status(500).json({ error: err.message })`
- You prompt for a webhook receiver and it validates the incoming payload with Zod, verifies the signature in middleware, and processes the event asynchronously instead of trusting the raw body and blocking the response
- You ask for a Fastify microservice and it uses the plugin system with proper encapsulation and TypeScript decorators instead of global middleware and `any`-typed request objects
- You request deployment setup and it includes graceful shutdown handlers and a `/health` endpoint instead of a bare `app.listen()` that gets killed mid-request when the container restarts

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
