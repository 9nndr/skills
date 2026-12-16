---
name: structure-basics
description: >-
  Lay out a Yii2 application — the entry script and config array, application components, and the
  dependency injection container that wires services together. Use when the user is setting up a
  Yii2 application config array and entry script to bootstrap the app; the user wants to configure a
  Yii2 application component such as db, cache, or a custom component accessed via Yii::$app; the
  user needs to register class dependencies in the Yii2 dependency injection container with
  Yii::$container. Keywords: yii2, structure, components, config, di-container, bootstrap, php74.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: yii2
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  framework: yii2
  framework-min: '2.0'
  tags:
    - yii2
    - structure
    - components
    - config
    - di-container
    - bootstrap
    - php74
    - yii3
    - params
    - alias
    - merge
    - service-locator
  related:
    - php/typed-properties
    - yii2/migrations
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Yii2 Application Structure

## When to use

- The user is setting up a Yii2 application config array and entry script to bootstrap the app.
- The user wants to configure a Yii2 application component such as db, cache, or a custom component accessed via Yii::$app.
- The user needs to register class dependencies in the Yii2 dependency injection container with Yii::$container.

## When NOT to use

- Do not scaffold the full Yii2 application structure for a one-off script; a micro-framework or plain PHP is enough.
- Do not apply Yii2 structure guidance when the project targets Yii3, which uses a different config and container model.

## Core guidance

- **Keep configuration in an environment-merged array** — Define the base config in `config/web.php` (or `console.php`) and merge environment overrides with `ArrayHelper::merge()` rather than duplicating whole config files.

## Quick recipe

1. Create `config/web.php` returning an array with `id`, `basePath`, `components`, and `params`. (verify: The entry script boots the app without configuration errors.)
2. Add an entry under `components` with a `class` and its properties, then access it via `Yii::$app->id`. (verify: `Yii::$app->id` returns the configured component instance.)
3. Call `Yii::$container->set(Interface::class, Impl::class)` in the bootstrap so injected classes resolve automatically. (verify: A controller type-hinting the interface receives the bound implementation.)

## Best practices

- List components or classes that must run on every request in the config `bootstrap` array rather than instantiating them manually in the entry script
- Register stateful services under `components` (accessed as `Yii::$app->id`) and put plain scalar values under `params` (accessed as `Yii::$app->params[key]`)
- Use `Yii::$container->set(Interface::class, Impl::class)` (or a closure definition) so type-hinted constructor arguments resolve automatically for classes Yii2 creates
- Configure a component with a `class` and its properties in the components array; let Yii2 instantiate it on first access instead of building it eagerly in the entry script

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Stuffing services into params | params are meant for scalars and are not lazily built, so objects there are constructed eagerly and lose component features. | Register services as `components` with a `class` definition instead of placing them in `params`. |
| Running application logic inside the config file | The config file runs on every request during bootstrap, so side effects there slow every request and hide behavior. | Keep config declarative; move any runtime work into a bootstrap component that runs after the app is built. |
| Instantiating services with new instead of the container | Manual instantiation hard-codes dependencies and bypasses container definitions, breaking testability and swapability. | Resolve the service via `Yii::createObject(Service::class)` or constructor injection so the container supplies dependencies. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Undefined path alias breaks class resolution** — Referencing an alias like `@app/runtime` that was never registered throws an InvalidArgumentException. Fix: Register the alias with `Yii::setAlias('@name', $path)` in the bootstrap before it is used.
2. **Array union drops nested config keys** — Merging config with the `+` operator or `array_merge` silently loses or clobbers nested component settings. Fix: Use `yii\helpers\ArrayHelper::merge()`, which merges nested arrays recursively.
3. **Yii::$app calls make code hard to test** — Reaching for `Yii::$app->component` deep inside a class hard-couples it to the global service locator. Fix: Inject the dependency through the constructor using the DI container instead of pulling it from `Yii::$app`.

## Version notes

- **Yii2 supports PHP 7.4 through 8.x** (PHP >=7.4) — Yii2 core runs on PHP 7.4 and remains compatible through PHP 8.x; constructor property promotion and enums are available only when the runtime is PHP 8.0+ or 8.1+.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/yii2/structure-basics.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/typed-properties](../../php/typed-properties/SKILL.md), [yii2/migrations](../../yii2/migrations/SKILL.md)  

<!-- graph-fragment: graph/fragments/yii2/structure-basics.yaml -->
