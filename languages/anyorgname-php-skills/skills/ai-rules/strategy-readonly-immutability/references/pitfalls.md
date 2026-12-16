---
parent-skill: strategy-readonly-immutability
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-readonly-immutability/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Readonly and Immutability

## Ignoring the return of a with-style method

Calling a with-style method and discarding its return value leaves the original
unchanged, so the intended update is silently lost.

**Why:** Developers used to mutating setters expect the object to change in place; with an
immutable object the change lives only in the returned copy.

**Fix:** Assign the result of every with-style call back to a variable and use that new
instance from then on.

## Returning the internal collection breaks immutability

Returning the object's internal mutable array or collection lets the caller change
the object's state from the outside.

**Why:** A readonly reference to the array is not enough if its elements or the array
contents can still be mutated by the caller who received it.

**Fix:** Return a copy or an immutable view of the collection so external code cannot mutate
the internal state.

## A shared mutable object mutated through an alias

Passing a mutable object to several holders lets one of them mutate it and change
what all the others see.

**Why:** The mutation happens through an alias far from where the surprise appears, producing
action-at-a-distance bugs that are hard to trace.

**Fix:** Make the object immutable, or hand each holder a defensive copy, so no holder can
affect another.
