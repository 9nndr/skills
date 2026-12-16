# AI Agents Skill

> Give your AI agent the patterns to build AI agents — tool-use, multi-step reasoning, and orchestration

## Install

```bash
npx skills add YepAPI/skills --skill ai-agents
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent how to build autonomous AI agents that use tools, reason across multiple steps, and coordinate sub-agents. It covers typed tool definitions with Zod schemas, the generate-execute-feed-back loop with `maxSteps` safety limits, structured output validation, and patterns for breaking complex tasks into focused sub-agents with scoped tool sets.

## Key Features

- **Typed Tool Definitions** — Define tools with descriptions and Zod parameter schemas so the model picks the right tool and validates arguments automatically
- **Multi-Step Reasoning Loop** — Send messages, receive tool calls, execute tools, feed results back, and repeat until the task is done — with configurable `maxSteps` to prevent runaway loops
- **Structured Outputs** — Use `generateObject()` with Zod schemas to guarantee the shape of AI responses, eliminating parsing errors
- **Agent Orchestration** — Break complex workflows into focused sub-agents with scoped tool sets, coordinated by a delegator agent
- **Safety and Validation** — Built-in retry logic with exponential backoff, result validation before feeding back to the model, and sanitization of untrusted data

## Use Cases

- Building an automated research assistant that searches databases, summarizes findings, and writes reports
- Creating a code review bot that reads PRs, runs analysis tools, and posts structured feedback
- Shipping a data extraction workflow that scrapes, cleans, validates, and stores structured data
- Adding customer service automation that looks up orders, processes refunds, and escalates edge cases

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
