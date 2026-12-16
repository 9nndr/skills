---
parent-skill: structure-basics
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Yii2 Application Structure

## Register startup work via the bootstrap array

List components or classes that must run on every request in the config `bootstrap` array rather than instantiating them manually in the entry script.

**Why:** The bootstrap array is the framework-supported hook for per-request startup, keeping the entry script minimal.

## Use components for services, params for scalars

Register stateful services under `components` (accessed as `Yii::$app->id`) and put plain scalar values under `params` (accessed as `Yii::$app->params[key]`).

**Why:** Components are lazily built objects with configuration; params are simple values, and conflating them breaks lazy loading.

## Bind interfaces to implementations in the container

Use `Yii::$container->set(Interface::class, Impl::class)` (or a closure definition) so type-hinted constructor arguments resolve automatically for classes Yii2 creates.

**Why:** Binding at the container lets controllers and services depend on interfaces while the container supplies concrete implementations.

## Rely on lazy component instantiation

Configure a component with a `class` and its properties in the components array; let Yii2 instantiate it on first access instead of building it eagerly in the entry script.

**Why:** Lazy instantiation means only the components a request actually touches are constructed, keeping bootstrap cheap.
