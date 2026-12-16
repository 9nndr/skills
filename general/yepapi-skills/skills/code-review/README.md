# Code Review Skill

> Review pull requests like a senior engineer who actually ships.

## Install

```bash
npx skills add YepAPI/skills --skill code-review
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to review code with a structured checklist that catches real problems: correctness first, then edge cases, security implications, performance issues, and test coverage. It emphasizes constructive feedback with suggested alternatives and avoids blocking PRs over style nitpicks, focusing on the issues that matter in production.

## Key Features

- **Correctness-First Review** — verifies the code actually does what the PR description claims before looking at anything else, catching the most important class of bugs first
- **Edge Case Analysis** — systematically checks for unhandled scenarios like empty inputs, null values, concurrent access, and boundary conditions that cause production incidents
- **Security Review** — flags authentication gaps, injection vulnerabilities, XSS risks, and improper authorization checks that could expose user data
- **Performance Check** — identifies N+1 queries, missing database indexes, unnecessary re-renders, and other patterns that degrade performance at scale
- **Constructive Feedback** — suggests specific alternatives instead of just pointing out problems, and approves PRs that are good enough rather than blocking on cosmetic preferences

## Use Cases

- Having your AI agent review pull requests against a consistent quality checklist before merging
- Catching security vulnerabilities in authentication and authorization code during review
- Identifying N+1 database queries and missing indexes before they hit production
- Establishing team code standards that focus on correctness and safety over style preferences

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
