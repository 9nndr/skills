# UseCase Template

**Location:** `shared/src/commonMain/kotlin/<pkg>/domain/usecase/<feat>/<Verb><Entity>UseCase.kt`

**Rules:**
- One file per use case.
- `operator fun invoke(...)` is the only public method.
- Suspend if I/O bound; pure if synchronous.
- Return `Result<T, Error>` — never throw.
- Depend on repository interface, never on impl.

## Simple wrapper (most common)

```kotlin
package <pkg>.domain.usecase.<feat>

import <pkg>.core.Result
import <pkg>.core.Error
import <pkg>.domain.model.<Entity>
import <pkg>.domain.repository.<Entity>Repository

class Get<Entity>UseCase(
    private val repository: <Entity>Repository,
) {
    suspend operator fun invoke(id: String): Result<<Entity>, Error> =
        repository.getById(id)
}
```

## Flow-returning

```kotlin
class Observe<Entities>UseCase(
    private val repository: <Entity>Repository,
) {
    operator fun invoke(): Flow<Result<List<<Entity>>, Error>> =
        repository.observeAll()
}
```

## With validation / multi-step

Use cases live in the **domain** layer — they must not depend on data-layer types like `SessionManager`. Declare a domain-owned port and let the data layer implement it:

**`shared/src/commonMain/kotlin/<pkg>/domain/session/SessionProvider.kt`**
```kotlin
interface SessionProvider {
    suspend fun getUid(): String?
}
```
Have the data-layer `SessionManager` implement `SessionProvider`, and bind in Koin: `single<SessionProvider> { get<SessionManager>() }`.

```kotlin
class Create<Entity>UseCase(
    private val repository: <Entity>Repository,
    private val session: SessionProvider,   // domain-owned interface, NOT data-layer SessionManager
    private val idGenerator: IdGenerator,
) {
    // Return Result<<Entity>, Error> (the repository's error bound), NOT
    // Result<<Entity>, <Entity>Error>: Result is covariant in E, so the
    // repository's Result<<Entity>, Error> does not narrow to the subtype.
    suspend operator fun invoke(input: <Entity>Input): Result<<Entity>, Error> {
        val userId = session.getUid()
            ?: return Result.Failure(<Entity>Error(message = "Not signed in"))
        if (input.name.isBlank()) {
            return Result.Failure(<Entity>Error(message = "Name required"))
        }
        val entity = <Entity>(
            id = idGenerator.generateId(),
            ownerId = userId,
            name = input.name,
        )
        return repository.create(entity)
    }
}
```

**Alternative:** skip `SessionProvider` and take `ownerId: String` as an `invoke` parameter, letting the caller resolve it. Either keeps the domain layer free of data-layer imports.

**Error messages:** "Not signed in" / "Name required" are *authored* user-facing validation messages — that's fine (error-handling rule 8). What a use case must **never** do is surface `Throwable.message`; exception → user-message conversion happens only in the data layer via `ErrorParser` + `<Entity>ErrorMapper` (see `templates/error-handling.kt.md`).