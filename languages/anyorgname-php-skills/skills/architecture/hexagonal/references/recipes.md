---
parent-skill: hexagonal
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/hexagonal/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Hexagonal Architecture (Ports & Adapters)

## Recipe: Build Hexagon

1. Declare a driven port interface in the domain for each outbound need, e.g.
`interface OrderRepository` with `save(Order $order): void`, typed only in domain terms.
   - Verify: The interface lives with the domain and references no framework or ORM type
2. Write a concrete adapter in the infrastructure layer that implements the port, e.g.
`EloquentOrderRepository implements OrderRepository`, mapping domain objects to rows.
   - Verify: The adapter satisfies the interface and no domain class references the adapter
3. In the composition root, bind the port to the adapter (e.g.
`$container->bind(OrderRepository::class, EloquentOrderRepository::class)`) and inject the
port into the core.
   - Verify: Swapping the binding to an in-memory adapter runs the core unchanged
