# AI Chatbot Skill

> Build production-ready chat interfaces with streaming responses, RAG retrieval, and conversation persistence

## Install

```bash
npx skills add YepAPI/skills --skill ai-chatbot
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build complete chat interfaces using the Vercel AI SDK. It covers streaming responses with `useChat()` and `streamText()`, context window management to stay within token limits, and RAG patterns that ground AI answers in your own data. Your agent will know how to persist conversations server-side, auto-scroll the UI, render markdown, and wire up stop-generation buttons.

Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) — $5 free credit, no card required.

## Key Features

- **Streaming Chat UI** — Client-side `useChat()` hook paired with server-side `streamText()` for real-time token-by-token responses instead of waiting for the full reply
- **Context Window Management** — Automatically trims oldest messages when approaching token limits while always preserving the system prompt
- **RAG Retrieval Pattern** — Embeds user queries, runs vector search, and injects top-k results as context so responses are grounded in your own data
- **Conversation Persistence** — Stores full message history server-side with `chatId`, `role`, `content`, and `createdAt` so users can resume chats
- **Stop Generation** — AbortController-based cancellation so users can halt long responses mid-stream

## Use Cases

- Building a customer support bot that answers questions from your help docs
- Adding a documentation assistant that searches your knowledge base with RAG
- Creating an AI-powered search interface for internal company data
- Shipping a chatbot MVP for a SaaS product in a weekend

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
