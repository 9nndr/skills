---
parent-skill: service-container
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Service Container Basics

## Re-declaring a service already loaded by the glob

Adding an explicit `App\Service\Foo:` entry for a class already covered by the
`App\:` resource glob silently overrides the autowired defaults, often dropping
autowiring or visibility settings.

**Why:** The later, explicit definition replaces the auto-registered one, so options you
did not repeat (like `autowire: true`) revert to their non-default state.

**Fix:** Only add an explicit entry to change specific settings, and keep it minimal so
it inherits `_defaults`; do not duplicate the whole definition.

## Type-hinting an interface with no alias

Type-hinting an interface that has no alias (or has several implementations)
raises `Cannot autowire ... references interface ... you should configure its
alias` at container compile time.

**Why:** The container cannot guess which implementation satisfies an interface unless an
alias names it.

**Fix:** Add an alias mapping the interface id to the chosen concrete service id, or
bind the specific argument to the intended implementation.

## Fetching a private service by id

Calling `$container->get('App\\Service\\Foo')` on the default private service
throws `ServiceNotFoundException`, even though the class is registered.

**Why:** Private services are inlined at compile time and are not retrievable by id from
the runtime container.

**Fix:** Inject the service through a constructor instead of fetching it; only mark it
`public: true` if an external caller genuinely must resolve it by id.
