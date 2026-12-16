---
name: clean-kotlin
description: Use when writing, editing, or reviewing Kotlin - null safety, data and sealed types, coroutines, and the slop patterns common in generated Kotlin such as the !! operator, nested scope functions, Java-style builders and getters, catch Exception around suspend calls, GlobalScope, and else branches on sealed when
---

# Clean Kotlin

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to Kotlin. The repository's ktlint or detekt configuration outranks it.

## Null safety

- No `!!`. It converts a compile-time guarantee into a runtime crash. Make the type non-null, or handle the null case where it is real.
- A type is nullable only when absence is a real state. Do not make a parameter nullable and then default it on the first line.
- `?.` and `?:` are for values that can be absent. A chain of them with a fallback at the end (`user?.profile?.name ?: ""`) usually means the types are too loose.
- `requireNotNull(value) { "message" }` or `checkNotNull` at the one place where an external value must be present.
- No `lateinit` to avoid passing a constructor argument.

## Types

- A value object is a `data class` with `val` properties.
- A closed set of alternatives is a `sealed interface`. A `when` over it has no `else` branch, so adding a variant is a compile error at every use.
- A closed set of constants is an `enum class`.
- A `@JvmInline value class` when two identifiers of the same primitive type could be swapped.
- `val` unless the variable is reassigned. `List`, `Map`, and `Set` unless the collection is mutated, and a mutable collection does not leave the function that owns it.
- No `Any` parameters and no `Map<String, Any?>` passed around as a record.
- `kotlin.time.Duration` instead of `Long` milliseconds.

## Write Kotlin, not Java

- Named and default arguments replace builders and telescoping overloads.
- Properties replace `getX()` and `setX()`.
- A top-level function replaces a class of static helpers. No `object StringUtils`.
- Constructor properties replace a field plus an assignment in `init`.
- An expression body when the function is one expression.
- `when` replaces an `if` and `else if` chain over one subject.
- String templates replace concatenation.
- No interface with one implementation, and no `Impl` suffix.

## Scope functions

- `let`, `run`, `apply`, `also`, and `with` are for a short block where they remove a repeated name. One level deep.
- No nested scope functions. Nobody can tell which `it` or `this` is which.
- `value?.let { use(it) }` is fine for one call. For anything longer, write `if (value != null)`.
- `apply` configures the object it is called on. It is not a general-purpose block.

## Errors

- `require(condition) { "message" }` for arguments and `check(condition) { "message" }` for state.
- No `catch (e: Exception)` that returns a default or only logs.
- Do not wrap a call in `runCatching` to discard the failure. Use it only when the `Result` is handled on both sides.
- Pick one way to report expected failures in a module, a sealed result type or exceptions, and stay with it.

## Coroutines

- Structured concurrency. Launch in a scope that has an owner and a lifetime. Never `GlobalScope`.
- A broad `catch` around a suspend call also catches `CancellationException` and breaks cancellation. Catch the specific exception, or rethrow cancellation.
- No `runBlocking` outside `main` and tests.
- A `suspend` function does not block a thread. Move blocking I/O to the dispatcher intended for it, and inject dispatchers that tests need to control.
- `coroutineScope` with `async` for parallel work that must all succeed.
- Expose `Flow` and `StateFlow`, keep the mutable version private.
- No `delay` used to wait for another coroutine.

## Extension functions

- An extension function earns its place by reading better at two or more call sites.
- No extension on `Any`, `String`, or another broad type for logic that belongs to one feature.

## Comments

- KDoc on public API says what the signature does not. No KDoc that repeats parameter names.

## Example

Slop:

```kotlin
// Gets the user name
fun getUserName(user: User?): String {
    try {
        return user!!.profile!!.name ?: ""
    } catch (e: Exception) {
        return ""
    }
}
```

Clean:

```kotlin
data class User(val profile: Profile)

data class Profile(val name: String)
```

Once the types say that a user has a profile and a profile has a name, the function is `user.profile.name` and does not need to exist. The original crashed on purpose with `!!`, caught its own crash, and answered with an empty string that some screen would then display.

## Tests

- Test names in backticks state the behaviour: `` fun `rejects an order with no line items`() ``.
- `runTest` for coroutine tests, with virtual time instead of real delays.
- Prefer a small hand-written fake to a mock that verifies every call.
