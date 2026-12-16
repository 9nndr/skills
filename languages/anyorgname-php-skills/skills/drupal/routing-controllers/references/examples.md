---
parent-skill: routing-controllers
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Route to a controller with access and upcasting

_A route shows a node title, restricted by permission, with the node upcast from the path._

## GOOD

```php version=8.1
# my_module.routing.yml
my_module.node_summary:
  path: '/summary/{node}'
  defaults:
    _controller: 'Drupal\my_module\Controller\SummaryController::show'
    _title: 'Summary'
  requirements:
    _permission: 'access content'

// src/Controller/SummaryController.php
namespace Drupal\my_module\Controller;
use Drupal\Core\Controller\ControllerBase;
use Drupal\node\NodeInterface;

final class SummaryController extends ControllerBase {
    public function show(NodeInterface $node): array {
        return ['#markup' => $this->t('Title: @t', ['@t' => $node->label()])];
    }
}
```

## BAD

```php version=8.1
# No requirements block => 403 for everyone; raw {id} => no upcasting.
my_module.node_summary:
  path: '/summary/{id}'
  defaults:
    _controller: 'Drupal\my_module\Controller\SummaryController::show'

// Controller loads manually and returns raw HTML (no cache metadata).
public function show($id) {
    $node = \Drupal::entityTypeManager()->getStorage('node')->load($id);
    return new Response('Title: ' . $node->label());
}
```

## WHY

The good route declares a `_permission` requirement so access is enforced before the controller, and names the placeholder `{node}` so Drupal upcasts it into a loaded `NodeInterface` (404 when missing). Returning a render array preserves cache metadata. The wrong version has no requirements (403 for all), loads the entity manually, and returns raw HTML that loses cacheability.
