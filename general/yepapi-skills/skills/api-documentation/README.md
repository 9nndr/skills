# API Documentation Skill

> API docs that stay in sync with your code — OpenAPI 3.1 generated from Zod schemas with interactive Scalar/Swagger UI

## Install

```bash
npx skills add YepAPI/skills --skill api-documentation
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to generate OpenAPI 3.1 specs directly from Zod validation schemas so documentation never drifts from implementation. It sets up interactive docs with Scalar or Swagger UI, includes realistic example requests and responses for every endpoint, documents all error codes, and uses URL-path versioning for breaking changes. No more hand-written YAML that goes stale the moment someone changes an endpoint.

## Key Features

- **Zod-to-OpenAPI generation** — Defines schemas once with Zod, uses them for both runtime validation and API spec generation, so docs and code can never go out of sync
- **Interactive docs UI** — Serves Scalar or Swagger UI at `/docs` with try-it-out functionality so developers can test endpoints directly from the browser
- **Realistic examples everywhere** — Every request body, response, and parameter includes real-looking example data instead of useless `"string"` placeholders
- **Consistent error documentation** — Documents all error responses (400, 401, 403, 404, 500) with a standard error shape across every endpoint
- **URL-path versioning** — Uses `/api/v1/` and `/api/v2/` prefixes for breaking changes, which is simpler to implement and debug than header-based versioning

## Use Cases

- You ask your AI to document your API and it generates an OpenAPI spec from your existing Zod schemas instead of writing a separate YAML file that will immediately go stale
- You prompt for a new endpoint and it registers the route with summary, description, request schema, and all response codes with realistic examples in the same file
- You ask for API docs and it serves an interactive Scalar UI at `/docs` where your team can read docs and test endpoints without leaving the browser
- You request API versioning and it sets up `/api/v1/` and `/api/v2/` route groups with clear migration notes between versions

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
