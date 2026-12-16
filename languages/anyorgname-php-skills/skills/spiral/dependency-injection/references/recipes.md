---
parent-skill: dependency-injection
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Spiral Dependency Injection

## Recipe: Bind And Inject

1. Declare `MailerInterface` and a concrete `SmtpMailer implements MailerInterface`
so consumers can depend on the abstraction.
   - Verify: The implementation satisfies the interface type
2. In a bootloader `defineBindings()`, return `[MailerInterface::class => SmtpMailer::class]`
and register the bootloader in the Kernel.
   - Verify: The container resolves MailerInterface to SmtpMailer
3. Type-hint `MailerInterface $mailer` in the consuming class constructor and let the
container autowire the bound implementation.
   - Verify: The consumer receives an SmtpMailer without calling the container itself
