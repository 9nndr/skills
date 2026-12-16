---
parent-skill: dependency-inversion
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Dependency Inversion Principle

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Injecting the container into domain classes | A class holding the container can pull any dependency at runtime, hiding its real needs and coupling the domain to the container. | Inject only the specific abstractions the class uses, and keep container access confined to<br>the composition root. |
| A mirror interface for every class | Blanket interfaces double the type count and imply flexibility that does not exist, adding indirection without a real seam. | Introduce an abstraction only where an implementation genuinely varies or a test seam is<br>needed; otherwise depend on the class directly. |
| Type-hinting the concrete class everywhere | Consumers bound to a concrete class cannot accept an alternative or a fake, so the class becomes a hard dependency scattered across the codebase. | Extract an interface the consumers depend on and type-hint that, binding it to the concrete<br>class once at the composition root. |
