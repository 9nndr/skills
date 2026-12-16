# TypeScript Skill

> Strict TypeScript that actually catches bugs — discriminated unions, proper inference, and zero `any` types

## Install

```bash
npx skills add YepAPI/skills --skill typescript
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to write TypeScript the way strict-mode demands — with discriminated unions, exhaustive pattern matching, proper generics, and no escape hatches. It prevents the lazy patterns AI models love to fall back on: sprinkling `any` everywhere, using `as` casts to silence errors, skipping null checks, and creating loose object types that defeat the purpose of TypeScript entirely.

## Key Features

- **Strict mode enforced** — `strict: true` is non-negotiable, which means `strictNullChecks`, `noImplicitAny`, `noUncheckedIndexedAccess`, and all the flags that actually make TypeScript useful
- **Discriminated unions over enums** — uses tagged unions with exhaustive `switch` statements so the compiler catches missing cases, instead of enums that are just fancy numbers
- **No `any` or `as` escape hatches** — forces the agent to solve type problems properly with generics, type guards, and inference instead of silencing the compiler with casts and `@ts-ignore`
- **Proper null handling** — uses optional chaining, nullish coalescing, and explicit type narrowing instead of non-null assertions (`!`) that hide runtime errors
- **Inference over annotation** — lets TypeScript infer where it can and annotates where it matters (function signatures, public APIs), keeping code clean without losing safety

## Use Cases

- You ask your AI to define API response types and it creates discriminated unions with `{ success: true; data: T } | { success: false; error: string }` instead of a loose `{ data?: any; error?: any }` object
- You prompt for a state machine and it generates a tagged union with exhaustive switch handling so adding a new state forces you to handle it everywhere
- You ask for a utility function and it uses proper generics with constraints instead of `(input: any): any` that makes the function useless for type checking
- You request shared types between frontend and backend and it builds a type-safe contract with Zod schemas that infer TypeScript types, not hand-written interfaces that drift out of sync

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
