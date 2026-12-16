---
parent-skill: entity-api
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Create and query a content entity through storage

_A service creates and lists content entities using the injected entity type manager._

## GOOD

```php version=8.1
use Drupal\Core\Entity\EntityTypeManagerInterface;

final class TaskRepository {
    public function __construct(private EntityTypeManagerInterface $etm) {}

    public function create(string $title): int {
        $storage = $this->etm->getStorage('task');
        $task = $storage->create(['title' => $title]);
        $task->save();
        return (int) $task->id();
    }

    public function openIds(): array {
        return $this->etm->getStorage('task')->getQuery()
            ->condition('status', 'open')
            ->accessCheck(TRUE)
            ->execute();
    }
}
```

## BAD

```php version=8.1
// Raw SQL bypasses hooks, access, translation, and cache invalidation.
$db = \Drupal::database();
$db->insert('task')->fields(['title' => $title])->execute();
$ids = $db->query('SELECT id FROM {task} WHERE status = :s', [':s' => 'open'])
    ->fetchCol();
```

## WHY

Creating via `$storage->create()->save()` and querying with `accessCheck(TRUE)` goes through the Entity API, so hooks fire, access is enforced, and caches invalidate. The raw SQL version skips all of that, causing stale caches, missing access control, and broken translation. Drupal 10+ also requires an explicit `accessCheck()`.
