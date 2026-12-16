---
parent-skill: module-development
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Register and inject a Drupal service

_A custom module needs a reusable service with the logger injected via the container._

## GOOD

```php version=8.1
# my_module.services.yml
services:
  my_module.greeter:
    class: Drupal\my_module\Greeter
    arguments: ['@logger.channel.default']

// src/Greeter.php
namespace Drupal\my_module;
use Psr\Log\LoggerInterface;

final class Greeter {
    public function __construct(private LoggerInterface $logger) {}
    public function greet(string $name): string {
        $this->logger->info('greeted @n', ['@n' => $name]);
        return "Hello $name";
    }
}
```

## BAD

```php version=8.1
// Greeter pulls the logger from the global container — hidden dependency, untestable.
final class Greeter {
    public function greet(string $name): string {
        \Drupal::logger('my_module')->info('greeted');
        return "Hello $name";
    }
}
```

## WHY

Injecting `LoggerInterface` via `arguments` in .services.yml makes the dependency explicit and unit-testable. The \Drupal static accessor hides the dependency and couples the class to the global container. Remember to run `drush cr` after adding the service.
