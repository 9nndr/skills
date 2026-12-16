# CSRF Protection Skill

> Your AI just built a form that transfers money on POST — any malicious site can submit that form using your user's session

## Install

```bash
npx skills add YepAPI/skills --skill csrf-protection
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to protect state-changing endpoints from cross-site request forgery attacks. Without this, any website can trick a logged-in user's browser into making requests to your app — transferring funds, changing emails, deleting accounts — all silently in the background with the user's valid session cookie.

## Key Features

- **SameSite Cookie Defaults** — Every cookie set with SameSite=Lax, blocking the majority of CSRF attacks at the browser level without any token logic
- **Double-Submit Cookie Pattern** — CSRF token sent in both a cookie and a custom header, so cross-origin requests from attacker sites fail validation
- **Framework-Aware** — Knows that Next.js Server Actions and SvelteKit form actions handle CSRF automatically, avoiding unnecessary duplicate protection
- **Origin/Referer Verification** — Checks Origin and Referer headers as defense-in-depth, catching attacks even if cookie settings are misconfigured
- **State-Change Discipline** — Ensures GET requests never modify data, so SameSite=Lax protection cannot be bypassed through navigation requests

## Use Cases

- AI builds a "change email" endpoint using cookies for auth but no CSRF token — an attacker's site silently changes the victim's email, then resets the password to take over the account
- AI uses GET requests to trigger actions like `/api/delete-account?confirm=true` — SameSite=Lax allows these through normal navigation, and any link or image tag triggers the action
- AI builds a SPA with cookie auth and no custom headers — cross-origin forms can submit POST requests with the user's cookies attached
- AI sets SameSite=None to fix a third-party integration issue — this disables the browser's built-in CSRF protection entirely

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
