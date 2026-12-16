# Tailwind CSS Skill

> Utility-first CSS done right — responsive design, dark mode, and the `cn()` merge helper instead of className chaos

## Install

```bash
npx skills add YepAPI/skills --skill tailwind
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to write clean, composable Tailwind CSS using utility classes, the `cn()` merge helper, and mobile-first responsive design. It prevents the patterns that make Tailwind code unmaintainable: arbitrary values like `w-[347px]`, scattered `!important` overrides, inline `style` attributes mixed with utilities, and giant unreadable className strings that nobody can merge or override safely.

## Key Features

- **`cn()` for class merging** — uses `clsx` + `tailwind-merge` via a `cn()` helper so conditional and variant classes merge correctly instead of duplicating or conflicting with each other
- **Mobile-first responsive** — builds layouts from small screens up with `sm:`, `md:`, `lg:` breakpoints instead of desktop-first styles with awkward mobile overrides
- **Design token discipline** — sticks to Tailwind's spacing, color, and typography scales instead of arbitrary values, keeping the design consistent and the CSS bundle small
- **Dark mode with variants** — uses `dark:` variant classes and CSS variables for theming instead of separate stylesheets or runtime JavaScript theme switching
- **Component-level composition** — groups related utilities into reusable component patterns and extracts repeated combinations into shared styles when className strings get too long

## Use Cases

- You ask your AI to build a card component and it uses `cn()` to merge base styles with conditional variants instead of string concatenation that breaks when two classes conflict like `p-4` and `p-6`
- You prompt for a responsive navigation bar and it builds mobile-first with `flex-col md:flex-row` instead of starting with a desktop layout and hiding things with `hidden md:block`
- You ask for a button with variants and it creates a `cn()`-based variant system with Tailwind classes instead of reaching for inline styles or adding `!important` to override specificity
- You request a dark mode toggle and it uses `dark:` variants tied to a CSS class strategy instead of generating a second set of component styles or conditional `style` props

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
