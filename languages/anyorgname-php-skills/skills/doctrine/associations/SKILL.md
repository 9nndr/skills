---
name: associations
description: >-
  Model relationships between Doctrine entities — OneToMany, ManyToOne, and ManyToMany, the owning
  versus inverse side, fetch modes, and avoiding the N+1 query problem. Use when the user sees many
  repeated queries when iterating a Doctrine collection and needs to fix the N+1 problem; the user
  must decide which side of a bidirectional Doctrine association owns the relationship and holds the
  foreign key; the user needs to model a relationship between Doctrine entities — one-to-many,
  many-to-one, or many-to-many. Keywords: doctrine, orm, associations, relationships, owning-side,
  fetch, n+1, performance.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: doctrine
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  tags:
    - doctrine
    - orm
    - associations
    - relationships
    - owning-side
    - fetch
    - n+1
    - performance
    - aggregate
    - boundary
    - scalar-fk
    - collection
  related:
    - doctrine/entities-mapping
    - doctrine/orm-basics
    - laravel/eloquent-relationships
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Doctrine Associations

## When to use

- The user sees many repeated queries when iterating a Doctrine collection and needs to fix the N+1 problem.
- The user must decide which side of a bidirectional Doctrine association owns the relationship and holds the foreign key.
- The user needs to model a relationship between Doctrine entities — one-to-many, many-to-one, or many-to-many.

## When NOT to use

- Do not create a direct ORM association across a bounded-context or aggregate boundary that should be referenced by id only.
- Do not map an association when one entity only needs another's identifier value, not a navigable object graph.

## Core guidance

- **Bound and paginate fetch-joined to-many collections** — When fetch-joining a to-many association, paginate with the Doctrine Paginator
rather than a raw LIMIT, and avoid joining several unbounded to-many collections
in one query.
- **Keep associations lazy and fetch-join per query** — Leave associations at the default LAZY fetch mode and pull related data on demand
with an explicit fetch join (`->leftJoin(...)->addSelect(...)`) in the queries
that need it, rather than mapping the association as EAGER.
- **The owning side holds the foreign key and drives persistence** — Put the owning side on the entity that holds the foreign-key column — the
ManyToOne side of a one-to-many, or the side with `inversedBy`. Doctrine only
reads changes from the owning side, and the inverse side uses `mappedBy`.

## Quick recipe

1. On the child entity, map the owning side with
`#[ORM\ManyToOne(inversedBy: 'items')] #[ORM\JoinColumn(nullable: false)]` so it
holds the foreign key back to the parent. (verify: The child table's migration includes the parent foreign-key column.)
2. On the parent, map the inverse side with
`#[ORM\OneToMany(mappedBy: 'order', targetEntity: Item::class)]`, initialize the
collection to `new ArrayCollection()`, and add `addItem()/removeItem()` that keep
both sides in sync. (verify: Adding an item through the helper sets the item's parent reference and appears in the collection.)
3. In the list query that displays parents with their children, add
`->leftJoin('o.items', 'i')->addSelect('i')` so the whole graph loads in one
query instead of N+1 lazy loads. (verify: A SQL log of the list endpoint shows a single joined query, not one query per parent.)

## Best practices

- Apply `cascade: ['persist', 'remove']` (or orphanRemoval) only when the related
entities are owned parts of the same aggregate, such as order line items
- Use a plain `#[ORM\ManyToMany]` only when the link is a pure set membership
- For a bidirectional association, update both sides inside a helper method (for
example `Order::addItem()` that sets `$item->setOrder($this)` and adds to the
collection) so the in-memory object graph stays consistent

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Typing a to-many association as a plain array | Doctrine hydrates to-many sides as a Collection (PersistentCollection); a plain array breaks lazy loading and change tracking on the relation. | Initialize the property to a `new ArrayCollection()` in the constructor and type it as `Collection`. |
| Blanket cascade including refresh and detach | cascade all includes refresh and detach, propagating operations across the graph in ways that trigger extra queries and unexpected state resets. | List only the cascades the aggregate needs, typically just persist and remove within the aggregate root. |
| Marking associations EAGER to avoid thinking about fetching | EAGER pulls the related graph on every query of the parent, so unrelated read paths pay for joins and hydration they never use. | Keep the mapping LAZY and add a targeted fetch join in the specific queries that traverse the association. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Counting a lazy collection hydrates every element** — Calling `count($order->getItems())` on a lazy collection can hydrate all items just to count them. Fix: Use the collection's `->count()` on an uninitialized PersistentCollection (which issues a COUNT), or a dedicated repository count query.
2. **Iterating a lazy collection fires one query per row** — Looping over parents and touching a lazy association inside the loop issues one extra query per parent — the N+1 problem. Fix: Fetch-join the association in the list query (`->leftJoin('o.customer', 'c')->addSelect('c')`), or enable Doctrine batch fetching for the association.
3. **Updating only the inverse side saves nothing** — Adding to the inverse-side collection without setting the owning side leaves the foreign key unwritten on flush. Fix: Set the owning side (the ManyToOne reference) in the sync helper; the inverse collection is for reads and in-memory consistency.

## Version notes

- **ORM 3 uses native lazy objects where available** (PHP >=8.1) — Doctrine ORM 3 generates lazy proxies with less reliance on the proxy generator,
using PHP native lazy objects on supported runtimes; behavior of lazy loading is
unchanged for application code.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/doctrine/associations.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [doctrine/entities-mapping](../../doctrine/entities-mapping/SKILL.md), [doctrine/orm-basics](../../doctrine/orm-basics/SKILL.md), [laravel/eloquent-relationships](../../laravel/eloquent-relationships/SKILL.md)  

<!-- graph-fragment: graph/fragments/doctrine/associations.yaml -->
