---
parent-skill: dependency-injection
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Dependency Injection

## Recipe: Register Compiler Pass

1. Create a class implementing `CompilerPassInterface` and, in `process(ContainerBuilder $container)`,
read tagged service ids with `$container->findTaggedServiceIds('app.handler')`.
   - Verify: The pass sees every service carrying the target tag
2. Add the pass from `Kernel::build(ContainerBuilder $container)` (or a bundle's
`build()`), optionally choosing a `PassConfig` type such as `TYPE_BEFORE_OPTIMIZATION`.
   - Verify: The pass runs during container compilation, before the cache is dumped
3. In the pass, wire the collected ids into the consumer with
`$container->getDefinition($id)->addMethodCall(...)` or `setArgument(...)`, then
confirm with `bin/console debug:container` that the arguments were injected.
   - Verify: `debug:container` shows the consumer receiving the tagged services

## Recipe: Collect Tagged Services

1. Declare the shared contract (e.g. `interface Notifier`) that every strategy
implements, then let `_instanceof` autoconfigure the tag on all implementors.
   - Verify: Each implementation resolves to a service tagged for the interface
2. Annotate each strategy with `#[AsTaggedItem(index: 'sms', priority: 10)]` to set a
lookup key and ordering, so consumers can select or iterate deterministically.
   - Verify: `iterator_to_array()` over the collection returns items in priority order
3. Inject the set with `#[AutowireLocator(Notifier::class)]` for on-demand lookup or
`#[AutowireIterator(Notifier::class)]` to loop over every strategy.
   - Verify: The consumer receives all tagged implementations without a manual list
