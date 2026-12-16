# RBAC Authorization Skill

> Your AI hid the admin button in the UI but forgot to check permissions server-side — any user who calls the API endpoint directly is now an admin

## Install

```bash
npx skills add YepAPI/skills --skill rbac-authorization
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to enforce role-based access control on every route with server-side middleware, not just UI hiding. Without this, your AI conditionally renders admin buttons in React but leaves the API endpoint wide open — any user who opens DevTools and sends a direct request can access admin functionality, delete other users' data, or escalate their own privileges.

## Key Features

- **Middleware Guards on Every Route** — Permission checks enforced as middleware so no endpoint is accidentally left unprotected, regardless of what the frontend shows or hides
- **Deny by Default** — Access is denied unless explicitly granted, so new endpoints are secure by default even if a developer forgets to add permission checks
- **Resource-Level Checks** — `can(user, "edit", resource)` verifies not just the role but whether this specific user can act on this specific resource, preventing editors from modifying other users' content
- **Role Hierarchy** — Admin > Editor > Viewer with inherited permissions, so you define permissions once and higher roles automatically include lower-level access
- **Audit Logging** — Every permission check logged with user, action, and resource, creating an audit trail for compliance and incident investigation

## Use Cases

- AI builds an admin panel and hides the link for non-admins — but `/api/admin/users` has no server-side check, so any authenticated user can list and modify all accounts
- AI checks `if (user.role === "editor")` to allow editing, but does not verify the editor owns the resource — editors can modify or delete anyone's content
- AI adds a new API endpoint and forgets to add permission middleware — with deny-by-default it would be locked down automatically, but without it the endpoint is public
- AI uses a simple `isAdmin: true` flag in the user object — an attacker modifies their JWT or session data to set the flag and gains admin access

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
