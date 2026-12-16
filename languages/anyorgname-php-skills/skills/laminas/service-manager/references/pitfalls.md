---
parent-skill: service-manager
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laminas Service Manager

## Overly broad canCreate hides missing services

An abstract factory whose `canCreate()` returns true for too many names intercepts requests for services that should have failed fast.

**Why:** Instead of a clear "service not found" error, callers get a wrong or half-built instance from the greedy abstract factory.

**Fix:** Constrain `canCreate()` to a precise prefix or interface check so it only claims names it can genuinely build.

## Registering a service with dependencies as invokable

A class listed under `invokables` is constructed with no arguments, so a required constructor dependency triggers an ArgumentCountError.

**Why:** Teams reach for invokables for brevity and forget the class gained a constructor dependency, producing a runtime crash on first resolution.

**Fix:** Move the entry to `factories` with a factory (or ReflectionBasedAbstractFactory) that supplies the dependencies.

## Shared stateful service leaks state across callers

A stateful service left shared (the default) returns the same instance to every caller, so mutations made by one caller are visible to the next.

**Why:** The bug is intermittent and depends on call order, making it hard to reproduce and easy to misattribute.

**Fix:** Set `shared` to false for that service, or refactor it to be stateless and pass per-call state as method arguments.
