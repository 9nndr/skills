---
parent-skill: associations
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Doctrine Associations

## Counting a lazy collection hydrates every element

Calling `count($order->getItems())` on a lazy collection can hydrate all items just to count them.

**Why:** PHP count on the loaded collection forces full initialization, pulling every related row into memory for a number you could get from SQL.

**Fix:** Use the collection's `->count()` on an uninitialized PersistentCollection (which issues a COUNT), or a dedicated repository count query.

## Iterating a lazy collection fires one query per row

Looping over parents and touching a lazy association inside the loop issues one extra query per parent — the N+1 problem.

**Why:** Each lazy proxy loads on first access, so a list of 100 orders that reads each order's customer runs 101 queries instead of 1 or 2.

**Fix:** Fetch-join the association in the list query (`->leftJoin('o.customer', 'c')->addSelect('c')`), or enable Doctrine batch fetching for the association.

## Updating only the inverse side saves nothing

Adding to the inverse-side collection without setting the owning side leaves the foreign key unwritten on flush.

**Why:** Doctrine computes association changes from the owning side only, so an inverse-only change is invisible to the unit of work.

**Fix:** Set the owning side (the ManyToOne reference) in the sync helper; the inverse collection is for reads and in-memory consistency.
