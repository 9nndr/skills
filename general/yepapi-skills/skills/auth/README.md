# Authentication Skill

> Secure auth out of the box — session management, OAuth providers, and CSRF protection instead of hand-rolled JWT nightmares

## Install

```bash
npx skills add YepAPI/skills --skill auth
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement authentication using battle-tested libraries like Better Auth, Auth.js, and Clerk instead of rolling custom JWT flows from scratch. It prevents the security disasters that AI-generated auth code is famous for: storing passwords in plain text or with weak hashing, implementing custom JWT signing without refresh token rotation, missing CSRF protection on auth endpoints, and putting sensitive tokens in localStorage where any XSS attack can steal them.

## Key Features

- **Library-first approach** — uses Better Auth, Auth.js, or Clerk depending on your stack instead of hand-writing JWT creation, verification, and refresh logic that inevitably has security holes
- **Session-based auth for web apps** — stores sessions in secure, httpOnly, sameSite cookies instead of JWTs in localStorage, because cookies are the only storage mechanism the browser protects from JavaScript access
- **OAuth and social providers** — integrates Google, GitHub, and other OAuth providers through library callbacks and redirect flows instead of manually constructing authorization URLs and token exchanges
- **Middleware route protection** — protects routes at the middleware layer so unauthenticated requests are blocked before they reach your page or API handler, not checked inside each individual component
- **Refresh token rotation** — implements proper token rotation on refresh so a stolen token can only be used once, and suspicious reuse triggers automatic session revocation

## Use Cases

- You ask your AI to add login to your app and it sets up Better Auth or Auth.js with a session strategy and secure cookies instead of writing a custom `/api/login` that signs JWTs and stores them in localStorage
- You prompt for Google sign-in and it configures the OAuth provider through your auth library with proper callback URLs and PKCE instead of manually hitting the Google token endpoint
- You ask for protected routes and it adds middleware that checks the session before any page renders instead of wrapping every page component in a `useEffect` that redirects after a flash of unauthenticated content
- You request role-based access and it extends the session with a `role` field checked in middleware instead of a client-side `if (user.role !== "admin")` that anyone can bypass

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
