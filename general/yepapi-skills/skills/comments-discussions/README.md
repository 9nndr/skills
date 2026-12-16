# Comments & Discussions Skill

> Threaded conversations that feel instant — optimistic UI, @mentions with notifications, emoji reactions, and a moderation queue

## Install

```bash
npx skills add YepAPI/skills --skill comments-discussions
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build a comment system with threaded replies via `parent_id`, optimistic UI that shows comments instantly while syncing with the server, @mention autocomplete with notifications, emoji reactions with proper uniqueness constraints, a moderation queue for flagged content, soft deletes that preserve thread structure, and cursor-based pagination. It prevents the typical comment system failures: orphaned threads from hard deletes, duplicate reactions, loading thousands of comments at once, and mentions that never trigger notifications.

## Key Features

- **Threaded replies** — Uses a `parent_id` foreign key for nested comments with a capped depth of 2-3 levels, fetching top-level comments with their reply trees in a single query
- **Optimistic UI** — Adds new comments to the UI immediately on submit, confirms with the server response, and rolls back gracefully on error so the conversation feels real-time without WebSockets
- **@mentions with notifications** — Parses `@username` in comment body with a dropdown autocomplete on keystroke, extracts mentions server-side, and sends notifications to mentioned users
- **Reactions with uniqueness** — Stores reactions in a separate table with a unique constraint on (commentId, userId, emoji) so users can react with different emojis but can't spam the same one
- **Moderation queue** — Flags comments based on word lists or user reports, holds them in a moderation queue with approve/reject actions, and soft-deletes removed comments to preserve thread structure

## Use Cases

- You ask your AI to add comments to a blog and it builds threaded replies with optimistic UI, cursor pagination, and soft deletes that show "deleted" placeholders instead of breaking the thread
- You prompt for a discussion feature and it creates @mention autocomplete that triggers on `@`, looks up users, and queues notifications for mentioned users on submit
- You ask for reactions and it models them in a separate table with a unique constraint per user per emoji per comment instead of a counter that allows duplicates
- You request content moderation and it adds a status field with flagging, a moderation queue UI, and auto-flagging based on configurable word lists

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
