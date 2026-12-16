---
name: typescript
description: "Strict TypeScript — discriminated unions, branded types, no any."
homepage: https://yepapi.com/skills/typescript
metadata:
  tags: [typescript, types, strict, type-safety]
---

# TypeScript

## Rules

- `strict: true` in tsconfig — non-negotiable
- Discriminated unions over enums: `type Status = "active" | "inactive"` not `enum Status { Active, Inactive }`
- `satisfies` operator for type-safe object literals: `const config = { ... } satisfies Config`
- `as const` for literal types: `const routes = ["/home", "/about"] as const`
- Branded types for IDs: `type UserId = string & { __brand: "UserId" }`
- No `any` — use `unknown` and narrow with type guards
- Generic constraints: `<T extends Record<string, unknown>>` not `<T extends object>`
- `Record<K, V>` over index signatures
- Exhaustive switch with `never`: `default: const _exhaustive: never = value`
- Return types on exported functions (inference for internal)

## Avoid

- `any` anywhere — including `catch (e: any)`
- Numeric enums — use string unions or const objects
- Type assertions (`as Type`) — use type guards instead
- `@ts-ignore` — use `@ts-expect-error` if absolutely necessary
- Non-null assertion (`!`) — handle the null case explicitly
