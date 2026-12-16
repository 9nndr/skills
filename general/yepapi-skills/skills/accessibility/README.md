# Accessibility Skill

> Build apps that everyone can use, not just people with a mouse.

## Install

```bash
npx skills add YepAPI/skills --skill accessibility
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build WCAG 2.1 AA compliant interfaces from the start. It covers semantic HTML elements instead of `div` soup, keyboard navigation for every interactive element, focus management for modals and route changes, color contrast ratios, proper form labels, ARIA attributes only when native HTML falls short, and screen reader testing practices.

## Key Features

- **Semantic HTML First** — uses `<button>`, `<nav>`, `<main>`, `<article>` instead of `<div onClick>` so assistive technologies understand your page structure without extra work
- **Keyboard Navigation** — ensures every interactive element is reachable and operable via keyboard, with proper focus management for modals (focus trap) and route changes (focus to content)
- **Color Contrast Compliance** — enforces 4.5:1 contrast ratio for normal text and 3:1 for large text (18px+ or 14px+ bold) so content is readable for users with low vision
- **Form Accessibility** — links every input to a visible `<label>` via `htmlFor`, adds `aria-describedby` for error messages, and includes a skip navigation link as the first focusable element
- **ARIA as a Last Resort** — applies ARIA attributes only when semantic HTML cannot express the interaction pattern, avoiding the common mistake of over-using ARIA in ways that confuse screen readers

## Use Cases

- Building any user-facing app that needs to work for all users, including those using screen readers or keyboard-only navigation
- Meeting government or enterprise accessibility compliance requirements (Section 508, ADA, EN 301 549)
- Adding a skip navigation link and proper focus management to a single-page app with client-side routing
- Testing your app with VoiceOver or NVDA to verify screen reader compatibility before launch

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
