---
parent-skill: autowiring
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/autowiring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Type-resolved constructor with one

_A service needs an autowired collaborator by type plus one value the container
cannot infer (an env-backed API key); avoid hand-writing a full definition._

## GOOD

```php version=8.2
final class WeatherClient
{
    public function __construct(
        private readonly HttpClientInterface $http,               // resolved by type
        #[Autowire('%env(WEATHER_API_KEY)%')] private readonly string $apiKey,
    ) {}
}
// services.yaml needs no entry for WeatherClient — autowiring handles the rest.
```

## Edge Cases

### Choosing a specific implementation of an interface

_When: Two services implement the interface and this one needs the non-default_

```php version=8.2
public function __construct(
    #[Autowire(service: 'App\\Notifier\\EmailNotifier')]
    private readonly NotifierInterface $notifier,
) {}
```

## BAD

```yaml version=6.4
services:
    # hand-listing arguments autowiring could resolve, plus a hardcoded secret
    App\Client\WeatherClient:
        autowire: false
        arguments:
            $http: '@http_client'
            $apiKey: 'live_secret_key_123'
```

## WHY

The good version lets autowiring resolve the typed collaborator and uses one
`#[Autowire]` for the value it cannot infer, so the constructor stays the single
source of truth. The wrong version disables autowiring, duplicates the signature
in YAML (which drifts on change), and bakes a secret into committed config.
