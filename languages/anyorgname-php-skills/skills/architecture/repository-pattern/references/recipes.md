---
parent-skill: repository-pattern
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Repository Pattern

## Recipe: Build Repository

1. Declare an interface per aggregate in the domain with collection-like methods, e.g.
`interface CustomerRepository` with `add(Customer $c): void` and `ofId(CustomerId $id): ?Customer`.
   - Verify: The interface names domain operations and mentions no ORM or SQL type
2. Write a concrete implementation in infrastructure that maps rows to aggregates, e.g.
`EloquentCustomerRepository implements CustomerRepository`, keeping all query building inside it.
   - Verify: The implementation returns reconstituted aggregates, never raw rows or a query builder
3. Bind the interface to the concrete repository at the composition root, and add an in-memory
implementation for tests that stores aggregates in an array.
   - Verify: A use-case test runs against the in-memory repository with no database
