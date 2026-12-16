# E2E Testing Skill

> Playwright tests that actually catch bugs — page objects, role-based locators, parallel execution, and CI with trace-on-failure

## Install

```bash
npx skills add YepAPI/skills --skill e2e-testing
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to write Playwright E2E tests using the Page Object Model, role-based locators that survive UI refactors, proper test isolation so tests never depend on each other, and CI configuration with retries and trace uploads on failure. It stops the agent from writing brittle tests with CSS selectors, manual sleep calls, and shared state that randomly breaks in CI.

## Key Features

- **Page Object Model** — Encapsulates page interactions in reusable classes (`LoginPage.login(email, password)`) so test files stay readable and changes to UI elements only need updating in one place
- **Role-based locators** — Uses `getByRole()`, `getByLabel()`, and `getByPlaceholder()` instead of fragile CSS selectors that break every time a class name changes
- **Test isolation** — Every test starts with fresh state using `beforeEach` setup, so tests pass reliably whether run individually, in parallel, or in any order
- **CI-ready configuration** — Sets up headless mode, automatic retries on flaky failures, trace capture on first retry, and screenshot-on-failure for debugging without re-running locally
- **Visual regression** — Uses `expect(page).toHaveScreenshot()` for pixel-level comparisons that catch unintended layout changes across browsers and viewports

## Use Cases

- You ask your AI to test a login flow and it creates a `LoginPage` class with role-based locators and asserts the redirect URL instead of checking for a CSS class on a div
- You prompt for CI setup and it configures Playwright with 2 retries, trace-on-first-retry, and parallel execution across Chromium and mobile viewports
- You ask for tests on a checkout form and each test creates its own cart state instead of relying on a previous test having added items
- You request visual regression testing and it sets up screenshot comparisons with baseline management and a clear update workflow

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
