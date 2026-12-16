# TDD Skill

> Write the test first, then make it pass, then clean up the code.

## Install

```bash
npx skills add YepAPI/skills --skill tdd
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to follow the test-driven development cycle: write a failing test, write the minimal code to make it pass, then refactor. It prioritizes integration tests over unit tests for vibe-coded apps, emphasizes testing behavior rather than implementation details, and ensures external dependencies are properly mocked while internal functions are tested through real usage.

## Key Features

- **Red-Green-Refactor Cycle** — enforces the discipline of writing a failing test first, then minimal passing code, then cleaning up, so every line of production code exists to satisfy a test
- **Integration Over Unit Tests** — prioritizes tests that exercise real behavior across modules instead of testing isolated functions, catching the bugs that actually matter in production
- **Colocated Test Files** — places tests next to source code (`feature.ts` + `feature.test.ts`) so related code stays together and nothing falls through the cracks
- **Descriptive Test Names** — uses clear names like `"should return 404 when user not found"` instead of `"test1"` so test failures immediately tell you what broke
- **Smart Mocking Strategy** — mocks external dependencies (APIs, databases, third-party services) but never internal functions, keeping tests realistic and maintainable

## Use Cases

- Building a new API endpoint with tests that verify every response code before writing any route logic
- Catching regressions early when refactoring a payment flow by running the full test suite after each change
- Adding test coverage to an existing feature before modifying it so you know immediately if something breaks
- Setting up a CI pipeline that rejects PRs with failing tests before they reach main

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
