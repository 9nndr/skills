---
parent-skill: module-development
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Drupal Module Development

## Use ContainerInjectionInterface::create for framework-instantiated classes

For controllers, forms, and plugins that Drupal instantiates, implement `create(ContainerInterface $container)` and pull dependencies from the container there rather than declaring them in a .services.yml file.

**Why:** Drupal builds these classes itself, so they are never listed as services; `create()` is the only injection point.

## Name hooks hook_MACHINENAME_suffix in the .module file

Implement hooks as functions named `MACHINENAME_hookname` (e.g. `my_module_form_alter`) in `my_module.module`, replacing the `hook` prefix with the module machine name.

**Why:** Drupal discovers hook implementations by function name pattern; a wrong prefix means the hook never fires.

## Inject services instead of calling the global container

Define services in `my_module.services.yml` with explicit `arguments` and inject them via the constructor; call `\Drupal::service()` only inside hooks and other procedural code that cannot receive injection.

**Why:** Constructor injection is testable and explicit, whereas the `\Drupal` static accessor hides dependencies and defeats unit testing.
