# Boundaries before layers

For new features and structural changes, trace one real interaction in both directions. MUST
identify who owns each mutable fact, who observes it and who ends the work. Distinguish a requested
operation from evidence it succeeded. Simulation belongs in tests and previews. Production MUST
expose unsupported capability honestly.

## Choose a boundary

DEFAULT to feature packages with an application composition root. Move to a Gradle module for
enforceable visibility, isolated tests, reuse or build isolation that offsets configuration cost.
Keep sibling features independent. Let the host coordinate routes through small values. MUST keep
module edges acyclic. Prefer implementation dependencies and expose api only for an intentional
public type. Check resolved build variants as well as declarations.

A static About page can depend on text rendering without importing a playback engine. If a shared UI
package exports feature types, move that mapping toward the feature. Do not just hide a dependency
while its types remain public. Keep reusable policy independent of SDK objects. Introduce a
repository to own data semantics, an interface for a real boundary, a use case for shared or
substantial policy and mapping for materially different models. Skip forwarding layers and
speculative base classes.

## Android baseline

DEFAULT to constructor injection and assembly at the application boundary. Keep framework lookups
out of business logic. A simple graph can use manual wiring. Koin is a candidate for new work, Hilt
an alternative. Verify scope identities, substitutions and disposal in an isolated graph. Adopt
existing compatible conventions. Changing the graph contract requires consultation.

PROJECT choices include supported platforms, SDKs, dependency versions and product capabilities.
PREFER the smallest implementation that makes failure and ownership testable. Show a consumer, error
case and boundary test for any new abstraction.
