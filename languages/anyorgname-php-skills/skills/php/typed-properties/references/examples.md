---
parent-skill: typed-properties
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Safely handle the uninitialized state

_A class declares typed properties and must avoid the uninitialized-access error._

## GOOD

```php version=8.0
final class User
{
    // Initialized via promotion — never uninitialized
    public function __construct(
        public string $name,
        public ?string $nickname = null, // absent is a valid state
    ) {}

    public function displayName(): string
    {
        return $this->nickname ?? $this->name;
    }
}
```

## Edge Cases

### Optional property set later, guarded with isset()

_When: A property is assigned after construction and may be read before then_

```php version=8.0
private ?Token $token; // no default: uninitialized until set

public function token(): ?Token
{
    return isset($this->token) ? $this->token : null;
}
```

## BAD

```php version=8.0
final class User
{
    public string $name; // never initialized

    public function greet(): string
    {
        // Error: Typed property User::$name must not be accessed before initialization
        return "Hi {$this->name}";
    }
}
```

## WHY

A non-nullable typed property with no default is uninitialized, and reading it
throws an `Error` rather than returning `null`. Initialize it in the constructor
(here via promotion), or make it nullable and guard reads with `isset()`.
