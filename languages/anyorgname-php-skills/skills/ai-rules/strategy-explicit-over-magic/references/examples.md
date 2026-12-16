---
parent-skill: strategy-explicit-over-magic
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-explicit-over-magic/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Declared members beat __get and __call magic

_A small value class exposes a name and an email. The task is to make it clear and
tool-friendly, not clever._

## GOOD

```php version=8.2
// Explicit: declared, typed properties and named accessors. Tools and readers
// see the whole API at a glance.
final class Contact
{
    public function __construct(
        private string $name,
        private string $email,
    ) {}

    public function name(): string { return $this->name; }
    public function email(): string { return $this->email; }
}
```

## BAD

```php version=8.2
// Magic: data hidden in an array, read via __get, written via __call. A typo
// like $c->emial silently returns null, and no tool can see the real fields.
final class Contact
{
    private array $data = [];
    public function __get($k) { return $this->data[$k] ?? null; }
    public function __call($m, $a) { $this->data[$m] = $a[0]; return $this; }
}
```

## WHY

The explicit version declares the fields and accessors, so the API is visible to
readers, autocomplete, and static analysis, and a mistyped name is an error. The
magic version hides the fields behind __get and __call, so typos fail silently and
no tool can verify usage — clever, but far harder to read and maintain.
