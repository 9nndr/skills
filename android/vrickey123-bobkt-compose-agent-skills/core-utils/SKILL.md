---
name: core-utils
description: Pure Kotlin typed domain error models (RootError, DataError, Result) replacing generic Throwable exceptions.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - DataError
  - RootError
  - Result Wrapper
  - Coroutines
  - Pure Kotlin
---

# Core: Utilities & Typed Error Primitives

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `RootError` | Root marker interface for all domain errors. |
| `DataError` | Typed domain errors (`DataError.Network`, `DataError.Local`) translated from infrastructure failures. |
| `Result<D, E>` | Custom sealed wrapper guaranteeing exhaustive compile-time error handling. |
| Exception Transparency | Invariant ensuring `CancellationException` is never caught or swallowed by utilities. |

## Core Rules & Guardrails
1. **Typed Error Hierarchy**: Model all domain errors as typed subtypes of `RootError` (e.g., `DataError`, `AuthError`).
2. **Never Catch CancellationException**: Always re-throw `CancellationException` to avoid breaking coroutine job cancellation.
3. **No kotlin.Result**: Never use `kotlin.Result` in domain or repository boundaries due to its lack of type safety (hardcoded to `Throwable`).
4. **Pure JVM Kotlin**: Zero platform `android.*` imports in `:core:utils`.
5. **Option 1 Over EmptyResult**: Use `Result<Unit, DataError.Network>` directly instead of an `EmptyResult` typealias.

## Code Templates & Assets
- [RootErrorTemplate.md](assets/RootErrorTemplate.md): Root `sealed interface RootError` marker interface.
- [DataErrorTemplate.md](assets/DataErrorTemplate.md): Typed `DataError` (`Network`, `Local`) and `AuthError` hierarchies.
- [ResultTemplate.md](assets/ResultTemplate.md): Custom `Result<D, E>` sealed interface wrapper.

## References
- [Core Utils Documentation](references/documentation.md)
- [Repository Error Modeling](../data-repository/references/error_modeling.md)

## Trigger Phrases
- "DataError", "RootError", "custom Result"
- "Typed Domain Errors", "CancellationException propagation", ":core:utils"
