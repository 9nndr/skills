# Compose state and effects

MUST keep domain decisions, sorting, eligibility, business validation, repositories and persistence
outside rendering. DEFAULT to ViewModel-produced immutable screen state. A route binds dependencies
and observes with lifecycle awareness on Android. Content consumes values and callbacks. Keep focus,
drawing, gestures and transient visuals local when no other owner coordinates them. Extract complex
geometry into testable pure functions. A ViewModel should not compute pixels from window dimensions.

Use remember for composition lifetime and rememberSaveable for small restorable UI values. Use
LaunchedEffect for work tied to presence and meaningful restart keys, DisposableEffect for paired
registrations, rememberUpdatedState for changing callbacks that must not restart work and a
composition scope for UI work triggered by gestures. Avoid side effects in rendering.

For an external prompt, track identity, intent and actual platform outcome separately. Clearing
before launch reduces replay but allows loss. Clearing after launch risks duplication. Reconcile
actual state on return and handle launch failure explicitly. Never promise exactly-once delivery
from an event stream. Exercise duplicate taps, disposal, recreation, denial, failure and recovery.
