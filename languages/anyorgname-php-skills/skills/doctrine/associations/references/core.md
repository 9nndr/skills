---
parent-skill: associations
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Doctrine Associations

## Cascade only within an aggregate

Apply `cascade: ['persist', 'remove']` (or orphanRemoval) only when the related
entities are owned parts of the same aggregate, such as order line items. Do not
cascade across independent aggregates.

**Why:** Cascade on shared or independent entities can delete or persist rows another part
of the system still owns, causing surprising data loss.

## Promote a many-to-many to a join entity when it carries data

Use a plain `#[ORM\ManyToMany]` only when the link is a pure set membership. As
soon as the relationship needs its own attributes (quantity, added-at, role),
model the join table as its own entity with two ManyToOne associations.

**Why:** A bare ManyToMany join table cannot hold extra columns; promoting it to an entity
is the only way to attach data to the relationship without a schema hack.

## Keep both sides of a bidirectional association in sync

For a bidirectional association, update both sides inside a helper method (for
example `Order::addItem()` that sets `$item->setOrder($this)` and adds to the
collection) so the in-memory object graph stays consistent.

**Why:** Doctrine persists from the owning side only, but application code reads both
sides; setting one and not the other leaves the object graph inconsistent in memory.
