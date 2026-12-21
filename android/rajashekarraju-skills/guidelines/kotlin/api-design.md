# Caller contracts

Identify callers and describe inputs, valid absences, output, side effects, ordering, cancellation
and failure. Inspect the owning module before exposing a type. DEFAULT to the least visibility a
real caller needs. Keep framework types at integration boundaries. Avoid universal repository
interfaces or service classes for pure functions.

## Decide from call sites

Use a member for intrinsic behavior, a narrow extension where the receiver makes the operation
clear, a top-level function for independent transformations and a collaborator when dependencies or
state need ownership. Consider a value class when two IDs can be swapped silently. Verify boxing,
Java access, validation, stored representation and migrations before changing existing signatures.
Keep shared contracts platform independent. Add platform bindings only for real variation.

Prefer exhaustive mappings of closed outcomes. An unknown server value needs a deliberate fallback.
Preserve unknown versus zero. Prefer smart casts and clear early returns, retaining cleanup
guarantees. Use guard syntax only when supported by the configured language level. Treat bad
programmer arguments separately from expected domain failure. Unsupported capability should be
observable, even when default methods exist.

## Acceptance

Check source compatibility including named arguments, binary compatibility for published consumers,
observable semantics and storage compatibility independently. Review API changes with the owner.
Compile and exercise affected consumers where possible. Keep an already-correct boundary intact.
