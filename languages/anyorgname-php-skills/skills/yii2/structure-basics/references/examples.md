---
parent-skill: structure-basics
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Configure a component and bind a dependency

_An app registers a cache component and binds a repository interface in the container._

## GOOD

```php version=7.4
// config/web.php
use yii\helpers\ArrayHelper;

$base = [
    'id' => 'app',
    'basePath' => dirname(__DIR__),
    'bootstrap' => ['di'],
    'components' => [
        'cache' => ['class' => yii\caching\FileCache::class],
    ],
    'params' => ['supportEmail' => 'help@example.com'],
];
return ArrayHelper::merge($base, require __DIR__ . '/web-local.php');

// bootstrap: bind the interface
Yii::$container->set(UserRepositoryInterface::class, DbUserRepository::class);
```

## BAD

```php version=7.4
// '+' union drops nested overrides; service stored in params + built with new.
$config = $base + require __DIR__ . '/web-local.php';
$config['params']['repo'] = new DbUserRepository(new Connection());
```

## WHY

ArrayHelper::merge() recursively merges nested component config so environment overrides apply. Binding the interface in the container lets type-hinted constructors resolve the implementation. The wrong version uses '+' (which keeps only left-hand nested keys), stores a service in params (no lazy loading), and instantiates it with new (hidden dependencies).
