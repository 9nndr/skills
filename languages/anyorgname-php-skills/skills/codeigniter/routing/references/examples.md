---
parent-skill: routing
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A filtered, verb-scoped route group

_CodeIgniter 4 admin routes share a prefix and an auth filter with typed segments._

## GOOD

```php version=8.1
// app/Config/Routes.php
$routes->group('admin', ['filter' => 'auth'], static function ($routes) {
    $routes->get('users/(:num)', 'Users::show/$1', ['as' => 'admin.users.show']);
    $routes->post('users', 'Users::create');
});
```

## Edge Cases

### Building a URL by route name

_When: A view links to a named route_

```php version=8.1
echo route_to('admin.users.show', $user->id);
```

## BAD

```php version=8.1
// Auto-routing on: every public Users method is a guessable URL,
// and the auth check must be repeated by hand in each action.
$routes->setAutoRoute(true);
```

## WHY

The good version disables surprise endpoints, applies auth structurally to the whole
group, and constrains the id segment. The wrong version relies on auto-routing, which
exposes every public method and forces per-action auth that is easy to forget.
