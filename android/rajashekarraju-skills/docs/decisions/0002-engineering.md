# 0002 · Engineering defaults

Accepted during Phases 1–4. MUST is an invariant, DEFAULT admits a justified exception, PREFER is a
suggestion and PROJECT requires a product decision. An agent may recommend revisiting a standard
when evidence conflicts, but changing an established contract requires consultation.

1. [Architecture](../../guidelines/principles/architecture.md) separates responsibilities by
   need. [Kotlin API design](../../guidelines/kotlin/api-design.md)
   and [concurrency](../../guidelines/kotlin/concurrency.md) apply independently of Android.
   Reconsider complexity when different screens replicate policy or an interface has no meaningful
   role.
2. [Runtime](../../guidelines/android/runtime.md) protects capability and lifetime boundaries.
   For Android, prefer Koin when a dependency injection framework is useful, Navigation 3 for new
   Compose apps, DataStore for simple settings and Room for relational records. Keep compatible
   existing choices. The networking stack is a PROJECT decision and new dependencies require
   approval.
3. [State](../../guidelines/compose/state.md)
   and [component contracts](../../guidelines/compose/components.md) keep business decisions out of
   rendering. [Material 3](../../guidelines/material3/theme.md) is the
   foundation. [Design](../../guidelines/material3/figma.md) owns product identity, subject
   to [accessibility](../../guidelines/compose/accessibility.md) and platform constraints.
   Render-time geometry stays near the UI.
4. [Evidence](../../guidelines/testing/evidence.md) follows risk. Preserve cancellation, observable
   failures and truthful production capability. Use deterministic regression checks and comparable
   performance workloads. Review privacy, storage, compatibility, recovery and final artifacts
   before release. Neither passing checks nor approval of a design implies permission to release.
