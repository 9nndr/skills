---
parent-skill: structure-basics
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Yii2 Application Structure

## Undefined path alias breaks class resolution

Referencing an alias like `@app/runtime` that was never registered throws an InvalidArgumentException.

**Why:** Yii2 resolves paths and namespaces through aliases; an unregistered alias cannot be expanded.

**Fix:** Register the alias with `Yii::setAlias('@name', $path)` in the bootstrap before it is used.

## Array union drops nested config keys

Merging config with the `+` operator or `array_merge` silently loses or clobbers nested component settings.

**Why:** The `+` union keeps only the left keys and `array_merge` renumbers integer keys, so nested overrides vanish.

**Fix:** Use `yii\helpers\ArrayHelper::merge()`, which merges nested arrays recursively.

## Yii::$app calls make code hard to test

Reaching for `Yii::$app->component` deep inside a class hard-couples it to the global service locator.

**Why:** Global locator access hides dependencies and makes the class impossible to unit test without a full app instance.

**Fix:** Inject the dependency through the constructor using the DI container instead of pulling it from `Yii::$app`.
