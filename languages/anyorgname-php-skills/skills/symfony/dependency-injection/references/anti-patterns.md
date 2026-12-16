---
parent-skill: dependency-injection
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Dependency Injection

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Injecting the whole container | It hides real dependencies, defeats compile-time checks, blocks autowiring, and turns<br>the class into a service-locator that is hard to test. | Inject the concrete collaborators through the constructor; if you truly need on-demand<br>access to a fixed set, inject a scoped `#[AutowireLocator]`, not the container. |
| Instantiating collaborators with new inside a service | Hard-constructing a collaborator bypasses the container, so it cannot be decorated,<br>mocked, or reconfigured, and shared state is duplicated per instance. | Declare the collaborator as a constructor argument and let autowiring supply the<br>container-managed instance. |
| Using setter injection for required dependencies | Setter injection allows a half-constructed object with null collaborators, deferring<br>failures to call time instead of catching them at construction. | Pass required dependencies through the constructor; reserve setter/method calls for<br>genuinely optional or circular wiring. |
