# API Design Skill

> Clean REST APIs with Zod validation, proper status codes, and consistent error formats — no more inconsistent endpoints

## Install

```bash
npx skills add YepAPI/skills --skill api-design
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to design REST APIs that are predictable, validated, and well-structured. It enforces RESTful resource naming, Zod schema validation on every input, proper HTTP status codes, and a consistent error response format across all endpoints. Without this skill, AI agents produce APIs where one endpoint returns `{ error: "not found" }` with a 200, another throws an unformatted 500, and none of them validate input before hitting the database.

## Key Features

- **RESTful resource naming** — uses plural nouns for collections (`/users`, `/posts`), proper nesting for relationships (`/users/:id/posts`), and HTTP verbs for actions instead of endpoints like `/getUser` or `/createPost`
- **Zod validation on every input** — validates request bodies, query parameters, and path params with Zod schemas that generate TypeScript types, catching malformed data before it touches your business logic
- **Consistent error format** — every error response follows the same shape with `status`, `code`, and `message` fields so clients can reliably parse and display errors instead of guessing the structure
- **Proper HTTP status codes** — returns 201 for creation, 204 for deletion, 400 for bad input, 404 for missing resources, and 409 for conflicts instead of returning 200 for everything or 500 for validation failures
- **Pagination, filtering, and sorting** — implements cursor-based or offset pagination with consistent query parameter conventions so list endpoints scale instead of returning every row in the database

## Use Cases

- You ask your AI to build a CRUD API for blog posts and it creates `/posts` with GET, POST, PATCH, DELETE using proper status codes and Zod validation instead of four separate `/createPost`, `/getPost`, `/updatePost`, `/deletePost` endpoints
- You prompt for error handling and it creates a centralized error handler with a consistent `{ status, code, message }` shape instead of each endpoint having its own `try/catch` that returns whatever string the developer felt like writing
- You ask for a search endpoint and it uses query parameters with Zod parsing (`?q=term&limit=20&cursor=abc`) instead of accepting unvalidated search input that gets interpolated into a database query
- You request an API for a mobile app and it returns properly structured responses with pagination metadata so the client knows if there are more pages instead of dumping the entire dataset in one response

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
