---
parent-skill: dependency-injection
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Slim Dependency Injection

## Container ignored because it was set too late

Class-name route handlers fail to resolve because the container was set after `AppFactory::create()`.

**Why:** Slim captures the container at app-creation time, so a container set afterwards is not used for resolution.

**Fix:** Call `AppFactory::setContainer($container)` before `AppFactory::create()`.

## NotFoundException for an unregistered service

Resolving an interface or non-autowirable service throws a container NotFoundExceptionInterface.

**Why:** The container cannot build an interface or an unconfigured service without a definition telling it how.

**Fix:** Add a definition mapping the interface or service id to a concrete factory or class.

## Shared service accumulates request-specific state

A container service is shared (built once), so storing per-request state on it leaks across requests in long-running servers.

**Why:** Most PSR-11 containers return the same instance each time, so mutable per-request state bleeds between requests.

**Fix:** Keep shared services stateless; pass per-request data as method arguments or request attributes.
