# User Profiles Skill

> Profile pages, settings, and account management done right — avatar uploads, public/private toggle, email verification, and safe account deletion

## Install

```bash
npx skills add YepAPI/skills --skill user-profiles
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build complete user profile features: settings pages with grouped sections, avatar upload with server-side resizing and CDN delivery, public/private profile toggle, activity timelines with cursor pagination, email change with verification, and account deletion with a 30-day soft-delete grace period. It prevents the common profile mistakes: storing full-size avatar images, switching emails without verifying the new one, hard-deleting accounts with no recovery, and profile URLs that break when usernames contain special characters.

## Key Features

- **Avatar upload with optimization** — Validates file type and size client-side, resizes to 256x256 and converts to WebP server-side with sharp, stores in S3/R2 with CDN delivery
- **Public/private profile toggle** — Public profiles are indexable with OpenGraph meta tags for social sharing; private profiles return 404 to non-authenticated visitors
- **Safe account deletion** — Soft-deletes with a 30-day grace period, disables login immediately, sends confirmation email, and allows cancellation during the window before hard delete
- **Email change verification** — Sends a verification link to the new email address and keeps the old email active until the new one is confirmed, preventing account lockout
- **Activity timeline** — Reverse-chronological feed of user actions with cursor-based pagination and lazy loading for performant display of long histories

## Use Cases

- You ask your AI to build a profile page and it creates an avatar uploader that resizes to 256x256 WebP, stores in S3 with a CDN URL, and shows a preview before upload
- You prompt for account settings and it builds a React Hook Form with sections for personal info, email change with verification flow, notification preferences, and danger zone with account deletion
- You ask for profile URLs and it sets up `/u/{username}` routes with username validation (alphanumeric, 3-30 chars, unique, no reserved words like "admin" or "api")
- You request account deletion and it implements soft delete with immediate login disable, 30-day grace period, cancellation option, and scheduled hard delete via cron job

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
