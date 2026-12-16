# OAuth Providers Skill

> Add "Sign in with Google/GitHub/Discord" to your app with secure token handling, PKCE, and account linking

## Install

```bash
npx skills add YepAPI/skills --skill oauth-providers
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement OAuth 2.0 flows for Google, GitHub, and Discord with proper security practices. It covers the Authorization Code flow with PKCE for public clients, server-side code exchange to keep client secrets off the frontend, CSRF protection via state parameters, token refresh logic, session management, and multi-provider account linking through an `accounts` table.

## Key Features

- **Authorization Code Flow with PKCE** — Secure OAuth for SPAs and mobile apps without exposing client secrets, using the modern PKCE extension instead of the deprecated Implicit flow
- **Multi-Provider Support** — Ready-to-use patterns for Google (`openid email profile`), GitHub (`read:user user:email`), and Discord (`identify email`) with correct scopes and endpoints
- **Token Refresh** — Store refresh tokens server-side and automatically refresh access tokens before they expire so users never get logged out unexpectedly
- **CSRF Protection** — Generate random state parameters, store them in session cookies, and verify on callback to prevent cross-site request forgery attacks
- **Account Linking** — Allow users to connect multiple OAuth providers to a single account via an `accounts` table, with proper handling of the "email already exists" edge case

## Use Cases

- Adding social login buttons so users can sign up with Google, GitHub, or Discord in one click
- Building API integrations that need ongoing access to a user's third-party data with token refresh
- Connecting workspace tools where users link their GitHub or Google accounts to your platform
- Shipping a multi-tenant SaaS where users can authenticate through their company's identity provider

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
