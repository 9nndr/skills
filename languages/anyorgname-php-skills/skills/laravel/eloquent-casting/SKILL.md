---
name: eloquent-casting
description: >-
  Convert Eloquent attributes to and from PHP types with the casts property — built-in casts, enum
  casts, encrypted and array/collection casts, custom CastsAttributes classes, and
  accessors/mutators. Use when the user wants an Eloquent attribute returned as a real PHP type —
  boolean, Carbon date, array, or object — instead of a raw string from the database; the user needs
  reusable, non-trivial attribute conversion — a value object, money type, or encrypted field — and
  reaches for a custom CastsAttributes class; the user stores a status or type column and wants
  Eloquent to return it as a backed PHP enum via an enum cast. Keywords: eloquent, casting, casts,
  accessors, mutators, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: laravel
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laravel
  framework-min: '10.0'
  tags:
    - eloquent
    - casting
    - casts
    - accessors
    - mutators
    - laravel
    - controller
    - json
    - array
    - mutation
    - datetime
    - serialization
  requires:
    - php/enums
  related:
    - laravel/eloquent-relationships
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Eloquent Attribute Casting

## When to use

- The user wants an Eloquent attribute returned as a real PHP type — boolean,
Carbon date, array, or object — instead of a raw string from the database.
- The user needs reusable, non-trivial attribute conversion — a value object,
money type, or encrypted field — and reaches for a custom CastsAttributes class.
- The user stores a status or type column and wants Eloquent to return it as a
backed PHP enum via an enum cast.

## When NOT to use

- Do not add a cast when the value is already the right primitive and the database
column type handles it — a plain integer column returned as an int needs no cast.
- Do not use this skill when the data is read through the query builder or a
non-Eloquent layer, since casts only apply to Eloquent model attributes.

## Core guidance

- **Prefer built-in casts before writing a custom cast** — Reach for a built-in cast — `boolean`, `integer`, `datetime`, `array`, `json`,
`collection`, `encrypted`, `decimal:2` — before writing a custom cast.
- **Cast status columns to backed enums** — Cast a fixed-set column to a backed enum — `'status' => OrderStatus::class` —
so the attribute is a type-safe enum instance on read and stores its scalar on write.

## Quick recipe

1. Generate a cast with `php artisan make:cast MoneyCast` and implement
`CastsAttributes` with typed `get()` and `set()` methods. (verify: The class exists under app/Casts and implements CastsAttributes.)
2. In `get()`, build the value object from the stored columns; in `set()`, return
an array mapping back to the storage columns. (verify: Reading the attribute returns the value object; saving persists the mapped columns.)
3. Register it in the model's `casts()` method or `$casts` array —
`'price' => MoneyCast::class` — then read and write the attribute as the value object. (verify: `$order->price` returns the value object and saving round-trips it to storage.)

## Best practices

- Use the modern `Attribute::make(get: ..., set: ...)` accessor/mutator for a
model-specific derived or formatted attribute that is not reused elsewhere
- Implement `CastsAttributes` with `get()` and `set()` when the same conversion
(a Money or Address value object) is reused across models
- Cast a JSON column to `collection` (or `AsCollection`) when you filter, map, or
reduce its contents, and to `array` when you only read or replace it wholesale
- Cast at-rest-sensitive fields with `encrypted`, `encrypted:array`, or
`encrypted:collection` so Eloquent transparently encrypts on write and decrypts
on read

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reimplementing a built-in cast as a hand-written accessor | Reinventing built-in casts adds untested code and diverges from framework<br>behavior other developers expect. | Use the corresponding built-in cast entry and keep accessors for genuinely<br>model-specific derived values only. |
| Converting attribute types in the controller | Type conversion in the presentation layer is repeated, easy to forget, and lets<br>raw values leak into business logic. | Move the conversion into the model's casts property so the attribute is always<br>the right type at the source. |
| Manually json_encode/decode a column everywhere | Manual encoding scatters the conversion, drifts between call sites, and forgets<br>edge cases like nulls and invalid JSON. | Declare `'meta' => 'array'` (or `collection`) once in the casts property and read<br>the attribute as native data everywhere. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Mutating an array cast in place does not persist** — With an `array` cast, `$model->options['key'] = 'x'` does not mark the attribute
dirty, so the change is silently lost on save. Fix: Reassign the whole attribute — `$model->options = [...$model->options, 'key' => 'x']` —
or use the `AsArrayObject` cast which tracks nested mutations.
2. **datetime cast serializes with the wrong format** — A bare `datetime` cast serializes to Laravel's default format; teams expecting a
specific wire format get surprising JSON output. Fix: Pin the format with `datetime:Y-m-d H:i:s` (or `immutable_datetime`) on the cast
so read, write, and serialization all agree.
3. **decimal cast returns a string, not a float** — The `decimal:2` cast returns a fixed-precision string, so strict `===` float
comparisons and arithmetic assumptions fail. Fix: Do money math with a decimal library or integer minor units, and compare the
cast value as a string rather than a float.
4. **Enum cast throws on a stored value outside the enum** — An enum cast calls `Enum::from()` on the stored scalar, so a legacy or corrupt
row with an unknown value throws a `ValueError` when the model hydrates. Fix: Backfill or migrate legacy rows to valid enum values before switching on the
enum cast, and add cases for every value already stored.

## Version notes

- **casts() method preferred from Laravel 11** — From Laravel 11 the recommended place for casts is a protected `casts()` method
returning an array; the `$casts` property still works for 10.x and back-compat.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/eloquent-casting.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [php/enums](../../php/enums/SKILL.md)  
**Related:** [laravel/eloquent-relationships](../../laravel/eloquent-relationships/SKILL.md)  

<!-- graph-fragment: graph/fragments/laravel/eloquent-casting.yaml -->
