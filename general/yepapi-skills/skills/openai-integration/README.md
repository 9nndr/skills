# OpenAI Integration Skill

> Ship GPT-powered features fast — streaming, function calling, structured outputs, and token management done right

## Install

```bash
npx skills add YepAPI/skills --skill openai-integration
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent the production patterns for integrating the OpenAI API into your app. It covers streaming completions with async iterators, function calling with typed tool schemas, structured outputs using JSON Schema and Zod, and smart token management. Your agent will know when to use `gpt-4o` vs `gpt-4o-mini`, how to handle rate limits with exponential backoff, and how to tune temperature for different tasks.

## Key Features

- **Streaming Completions** — Real-time token-by-token output using `stream: true` with async iterators so users never stare at a loading spinner
- **Function Calling** — Define typed tool schemas and handle `tool_calls` in responses so GPT can interact with your app's APIs and databases
- **Structured Outputs** — Use `response_format` with JSON Schema or Zod to get guaranteed, parseable response shapes every time
- **Token Management** — Estimate token counts, trim context to stay within limits, and select the right model for the job to control costs
- **Error Handling** — Graceful handling of 429 rate limits, 500 errors, and timeouts with exponential backoff and retry logic

## Use Cases

- Adding AI-powered content generation to a SaaS product (summaries, rewrites, translations)
- Building a data extraction pipeline that pulls structured fields from unstructured text
- Creating a classification system that categorizes support tickets, feedback, or documents
- Shipping an AI feature that calls your app's functions based on natural language instructions

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
