---
parent-skill: dependency-inversion
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Dependency Inversion Principle

## Recipe: Invert Dependency

1. Name the role the consumer needs and declare an interface for it in the consumer's module,
e.g. `interface Mailer` with `send(Message $message): void`.
   - Verify: The interface is phrased in the consumer's terms, not a backend's API
2. Replace any `new Concrete()` with a constructor parameter typed to the interface, e.g.
`public function __construct(private Mailer $mailer) {}`.
   - Verify: The class references only the interface and never constructs the concrete class
3. Register the binding once in the composition root, e.g.
`$container->bind(Mailer::class, SmtpMailer::class)`, so consumers receive the concrete type.
   - Verify: Rebinding to a fake mailer in a test injects it everywhere with no consumer change
