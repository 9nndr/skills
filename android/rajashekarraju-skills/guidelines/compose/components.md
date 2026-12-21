# Reusable component contracts

Start from caller variations. A shared primary action can constrain typography and accept a label. A
card with arbitrary trailing controls benefits from a slot. A nullable slot can remove its
surrounding gap. Expose a layout scope only when the caller needs its capabilities. Prefer
meaningful variants to incompatible flag combinations.

For layout emitters, default to required inputs, then modifier with an empty Modifier default,
optional controls and a trailing content lambda where useful. Apply the caller modifier once at the
root on every path. Order sizing, clipping, interaction and padding intentionally. A caller's outer
margin and a control's inner hit area are different responsibilities.

Keep product art local unless it represents a shared contract. Extract for cohesive responsibility,
reuse, independent testing or complex drawing. Avoid wrappers that only forward arguments. Verify
optional content, long labels, disabled state, accessibility and caller-supplied constraints.
Preserve API compatibility.
