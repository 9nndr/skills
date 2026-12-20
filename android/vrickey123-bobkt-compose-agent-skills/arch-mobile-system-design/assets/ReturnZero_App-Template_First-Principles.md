# Return Zero App Template First Principles

## Terms
- Boundary Discipline: Compose + Hilt + OkHttp + Coil is the established Android combo. What separates a working app from a maintainable one is where the layers cut.
- Code Shape: Where the layers cut and who enforces it.
- Data Paths: How reads, writes, and errors move.

## Code Shape
### Layering is the contract, not a preference (dd1)
Features that skip the boundary become unowned code, harder to test, harder to maintain.

### The repository is the only thing that knows there's a network (dd2)
Everything above it sees a `Flow`, everything below it is plumbing.

### Multi-module is a day-one decision (dd6)
The build cost compounds linearly with feature count, smaller modules let gradle be more efficient in incremental builds.

## Data Path
### Tap > Render must beat the network round trip (dd3)
The write path inverts the read path: optimisitic UI first, server ack as a side effect.

### Errors are normal, not exceptional (dd4)
Retry budget, banner state, idempotency keys are all required. Silent failure is the worst outcome on a flaky network.

### Pagination is cursor or wrong
Offset drifts under top-insert, only opaque cursors survive a re-ranking server.

## Multi-Module Structure
### Multi-module structure is `feature:foo`, `feature: foo-data`, `feature:foo-api`, `lib:network`, `lib:database` (dd6)
1. `feature: foo` for UI + ViewModels
2. `feature:foo-data` for repository, DI, network-to-domain model Mappers
3. `feature:foo-api` for the interfaces, domain models, UseCases
4. shared library modules for `lib:network`, `lib:database`, `lib:designsystem`, `lib:common`

## Image Loading
### Image Loading is where performance dies quietly (dd7)
Principles to follow:
1. Placeholder `aspectRatio` to load image to fit, nothing more
2. Downsampled decode size for background download
3. two-tier image cache for in-memory and disk
4. memory pressure handling with `onTrimMemory()` to free memory before OOM killer

## Push
### The Push server wakes the phone with FCM data payload as trigger (dd8)
FCM data payload as trigger > WorkManager > `repository.refresh()`