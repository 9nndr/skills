---
name: react
description: "Modern React hooks, composition, and Suspense — no class components."
homepage: https://yepapi.com/skills/react
metadata:
  tags: [react, hooks, components, frontend]
---

# React

## Rules

- Functional components only — no class components
- Hooks at the top level only — never inside conditions, loops, or nested functions
- `useMemo`/`useCallback` only when there's a measured performance issue — don't premature-optimize
- Error boundaries for crash recovery (still class-based, that's fine)
- Suspense for async data with fallback UI
- Composition over prop drilling — use children, render props, or context
- Custom hooks for shared stateful logic — prefix with `use`
- Keys on list items — use stable IDs, never array index (unless static list)
- Controlled inputs for forms — value + onChange
- `useEffect` cleanup for subscriptions, timers, listeners

## Avoid

- Class components (except error boundaries)
- `forwardRef` in React 19+ (ref is a regular prop now)
- `useEffect` for derived state — compute during render instead
- `useEffect` for event handlers — handle in the event callback
- Prop drilling through 3+ levels — use context or composition
