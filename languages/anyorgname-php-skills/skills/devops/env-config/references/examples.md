---
parent-skill: env-config
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Validate and cast env config at boot

_Reading and validating configuration from the environment into a typed object at application boot._

## GOOD

```php version=8.2
final class Config
{
    public function __construct(
        public readonly string $dbDsn,
        public readonly bool $debug,
        public readonly int $cacheTtl,
    ) {}

    public static function fromEnv(): self
    {
        $dsn = getenv('DB_DSN');
        if ($dsn === false || $dsn === '') {
            throw new RuntimeException('DB_DSN is required');
        }
        return new self(
            dbDsn: $dsn,
            debug: filter_var(getenv('APP_DEBUG'), FILTER_VALIDATE_BOOL),
            cacheTtl: (int) (getenv('CACHE_TTL') ?: 3600),
        );
    }
}
```

## Edge Cases

### The .env.example that documents the contract

_When: You want a committed template with no real secrets_

```dotenv version=8.2
DB_DSN=mysql://user:pass@localhost/app
APP_DEBUG=false
CACHE_TTL=3600
```

### PHP 7.4 without constructor promotion or readonly

_When: The target runtime is PHP 7.4_

```php version=7.4
final class Config {
    public string $dbDsn;
    public function __construct(string $dbDsn) { $this->dbDsn = $dbDsn; }
}
```

## BAD

```php version=8.2
// hardcoded secret + string "false" is truthy, so debug is always on
$dbDsn = 'mysql://root:hunter2@db/app';
if (getenv('APP_DEBUG')) { enableDebug(); }
```

## WHY

The good version reads each variable once, fails fast on a missing required key,
casts `APP_DEBUG` with `FILTER_VALIDATE_BOOL`, and exposes a typed object — no
secret in code. The wrong version hardcodes the DB password and treats the string
`"false"` as truthy, leaving debug permanently on. On PHP 7.4 the same shape holds
without promotion or `readonly`.
