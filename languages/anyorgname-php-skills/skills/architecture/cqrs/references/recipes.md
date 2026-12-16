---
parent-skill: cqrs
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CQRS (Command Query Responsibility Segregation)

## Recipe: Build Cqrs

1. Define an immutable command carrying the intent's data (e.g. `final class RenameCustomer`) and a
handler whose `handle()` applies the change and returns `void`.
   - Verify: The handler mutates state and returns nothing beyond an optional new id
2. Define a query (e.g. `final class CustomerProfile`) and a handler returning a view-shaped read
model DTO with no side effects.
   - Verify: The query handler only reads and returns data the screen needs
3. Route commands and queries through a small dispatcher (or the framework's message bus) that maps
each message to its single handler, registered at the composition root.
   - Verify: Dispatching a command invokes only its handler; dispatching a query returns its read model
