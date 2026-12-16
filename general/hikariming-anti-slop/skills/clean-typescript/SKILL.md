---
name: clean-typescript
description: Use when writing, editing, or reviewing TypeScript (.ts, .tsx) - idioms and the common slop patterns in generated TypeScript, such as any, casts, optional-chaining sprays, I-prefixed single-use interfaces, and JSDoc that repeats the types
---

# Clean TypeScript

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to TypeScript. The repository's `tsconfig`, ESLint, and formatter configuration outrank it.

## Types

- No `any`. Not in a signature, not in a cast, not as a generic argument.
- `unknown` is for untrusted input only. Narrow it once at the boundary with the repository's schema validator or a type guard, then pass the concrete type.
- No `as` to silence the checker and no non-null `!`. Both tell the compiler something you have not proven. `as const` and `satisfies` are fine.
- No `@ts-ignore`. `@ts-expect-error` is allowed with the reason on the same line.
- No `Function`, `object`, or `{}` as a type. Write the signature or the shape.
- Model alternatives as a discriminated union, not as one object with optional fields and boolean flags. `{ status: "loaded"; user: User } | { status: "failed"; error: Error }`, not `{ user?: User; error?: Error; isLoading: boolean }`.
- A closed set of strings is a literal union or the enum style the repository already uses.
- Derive types instead of copying them: `Pick`, `Omit`, `ReturnType`, `z.infer`. One shape has one definition.
- Exported functions declare their return type. Locals rely on inference: `const count: number = 0` is noise.
- Add a generic parameter only when two call sites need different types.

## Naming

- `camelCase` for values and functions, `PascalCase` for types and components, `UPPER_SNAKE_CASE` for module constants.
- No `I` prefix on interfaces and no `Type` or `Interface` suffix. `User`, not `IUser` or `UserType`.
- Units belong in the name: `timeoutMilliseconds`, `maxUploadBytes`.
- Booleans read as a statement: `isActive`, `hasAccess`, `shouldRetry`.

## Error handling

- The `catch` variable is `unknown`. Narrow with `instanceof` before reading it.
- No `catch` that logs and returns `null`, `undefined`, `[]`, or `{}`. The caller cannot tell failure from an empty answer.
- `?.` and `??` are for values the type says may be absent. On a required value they hide a bug: fix the type or fix the caller.
- No `|| []`, `|| {}`, or `?? ""` fallbacks for values that should always be there.
- Throw `Error` objects. Pass the original with `{ cause }` when wrapping.

## Async

- Every promise is awaited, returned, or explicitly handled. No floating promises.
- No `async` on a function that never awaits.
- Independent calls run together with `Promise.all`, not one `await` per loop turn.
- Do not wrap a promise in `new Promise`.

## Structure

- Functions and plain objects first. A class with only static methods or with one method is a function.
- No interface plus `Impl` class when there is one implementation.
- Named exports. Follow the repository where it uses default exports.
- No barrel `index.ts` that re-exports a directory unless the repository already has them. Import from the defining file.
- No `utils.ts` or `helpers.ts` catch-all. Put the function next to its caller.

## Comments

- No JSDoc that restates the signature. `@param userId - The user ID` and `@returns {Promise<User>}` add nothing the types do not.
- JSDoc on an export is for behaviour the types cannot express: units, side effects, thrown errors.

## Example

Slop:

```ts
// Interface for user service
export interface IUserService {
  getUser(id: string): Promise<any>;
}

export class UserServiceImpl implements IUserService {
  /**
   * Gets a user by id.
   * @param id - The id
   * @returns The user
   */
  async getUser(id: string): Promise<any> {
    try {
      const res = await fetch(`http://localhost:3000/users/${id}`);
      const data = await res.json();
      return data?.user ?? null;
    } catch (error) {
      console.error("Error fetching user:", error);
      return null;
    }
  }
}
```

Clean, with the validator the repository already uses:

```ts
export async function fetchUser(userId: string, apiBaseUrl: URL): Promise<User> {
  const response = await fetch(new URL(`users/${userId}`, apiBaseUrl));
  if (!response.ok) {
    throw new Error(`Fetching user ${userId} failed with HTTP ${response.status}`);
  }
  return userSchema.parse(await response.json());
}
```

The interface had one implementation, the class had one method, the URL was hardcoded, the response was never checked, and every failure came back as `null`.

## Check

`tsc --noEmit` and the repository's lint script pass with no new suppressions.
