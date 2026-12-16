---
parent-skill: service-container
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Minimal services.yaml with defaults, bind, and alias

_A typical `config/services.yaml`: private autowired defaults, a scalar bind, and
an interface alias — no per-service boilerplate._

## GOOD

```yaml version=6.4
services:
    _defaults:
        autowire: true
        autoconfigure: true
        public: false
        bind:
            $projectDir: '%kernel.project_dir%'

    App\:
        resource: '../src/'
        exclude:
            - '../src/Kernel.php'
            - '../src/Entity/'

    # Point the interface at a concrete implementation
    App\Notifier\NotifierInterface: '@App\Notifier\SmsNotifier'
```

## Edge Cases

### Override one setting on a single service

_When: One service needs a custom argument but should keep the defaults_

```yaml version=6.4
App\Service\ReportBuilder:
    arguments:
        $timeout: 30
```

## BAD

```yaml version=6.4
services:
    # public everywhere + invented ids + hardcoded config
    app.report_builder:
        class: App\Service\ReportBuilder
        public: true
        arguments:
            - 'smtp://user:pass@mail.example.com'   # secret baked into config
```

## WHY

The good version leans on private autowired defaults, binds the one scalar the
container cannot infer, and aliases the interface to a concrete class. The wrong
version invents a short id, makes the service public (service-locator smell), and
hardcodes a credential into committed configuration.
