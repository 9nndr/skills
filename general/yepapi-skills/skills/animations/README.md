# Animations Skill

> Add smooth, performant animations to your React app with Framer Motion — transitions, scroll reveals, layout animations, and accessibility built in

## Install

```bash
npx skills add YepAPI/skills --skill animations
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement animations using Framer Motion the right way. It covers `AnimatePresence` for mount/unmount transitions, scroll-triggered reveals with `useScroll()` and `useTransform()`, automatic layout animations with the `layout` prop, staggered list animations with variants, and `prefers-reduced-motion` respect for accessibility. Your agent will only animate `transform` and `opacity` for GPU-accelerated performance and keep durations snappy (200-400ms for UI, 400-800ms for pages).

## Key Features

- **Mount/Unmount Animations** — `AnimatePresence` wraps conditional renders so elements animate in and out gracefully instead of popping in and vanishing
- **Scroll-Triggered Reveals** — `useScroll()` and `useTransform()` for parallax effects and scroll-triggered content reveals that bring pages to life
- **Layout Animations** — The `layout` prop automatically animates reorders, resizes, and position changes without manual keyframe math
- **Staggered List Animations** — Variants with `staggerChildren` so list items cascade in one after another instead of all appearing at once
- **Reduced Motion Respect** — `useReducedMotion()` hook disables non-essential animations for users who have set `prefers-reduced-motion` in their OS

## Use Cases

- Building a landing page with scroll-triggered section reveals and parallax hero effects
- Adding micro-interactions to buttons, cards, and modals that make the UI feel polished
- Creating smooth page transitions between routes in a Next.js app
- Animating a product demo or feature walkthrough with sequenced motion

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
