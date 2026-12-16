# React Skill

> Modern React the way it should be — hooks, composition, and Suspense instead of class components and useEffect spaghetti

## Install

```bash
npx skills add YepAPI/skills --skill react
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to write modern React using functional components, proper hook patterns, and composition over inheritance. It stops the agent from generating class components, abusing `useEffect` for data fetching, prop drilling through ten layers of components, and creating unnecessary re-renders with poor state management. The result is React code that's clean, performant, and actually maintainable.

## Key Features

- **Functional components only** — no class components, no `componentDidMount`, no `this.state` — just functions with hooks that are easier to read, test, and compose
- **Proper hook discipline** — enforces rules of hooks, custom hooks for shared logic, and correct dependency arrays instead of stale closures and infinite loops
- **Composition over prop drilling** — uses context, compound components, and render patterns to share data without threading props through every intermediate component
- **Suspense and concurrent patterns** — leverages Suspense boundaries for loading states and `React.lazy` for code splitting instead of manual loading booleans everywhere
- **Performance by default** — applies `useMemo`, `useCallback`, and `React.memo` where they actually matter, not sprinkled randomly across every component

## Use Cases

- You ask your AI to build an interactive form and it uses `useState` with controlled inputs and a custom `useForm` hook instead of a class component with `this.handleChange`
- You prompt for a data dashboard and it wraps async components in Suspense boundaries with proper fallbacks instead of `useEffect` + `isLoading` state + conditional rendering
- You ask for a theme system and it creates a context provider with a custom `useTheme` hook instead of passing `theme` as a prop through every single component
- You request a component library and it builds composable primitives with `children` and slots instead of monolithic components with thirty props

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
