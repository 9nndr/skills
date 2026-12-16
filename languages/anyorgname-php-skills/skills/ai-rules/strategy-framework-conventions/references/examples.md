---
parent-skill: strategy-framework-conventions
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-framework-conventions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Add an endpoint the framework way, not a bespoke one

_The task is to add a JSON endpoint to an existing Laravel app that already uses
controllers, the router, and Eloquent everywhere._

## GOOD

```php version=8.2
// Conventional: controller in app/Http/Controllers, injected via the container,
// route registered through the framework router.
final class InvoiceController extends Controller
{
    public function show(int $id, InvoiceRepository $repo): JsonResponse
    {
        return response()->json($repo->find($id));
    }
}
// routes/api.php
Route::get('/invoices/{id}', [InvoiceController::class, 'show']);
```

## BAD

```php version=8.2
// Bespoke: a hand-rolled dispatcher, global singleton, and raw PDO — none of it
// matches how the rest of the app is built.
$GLOBALS['db'] = new PDO($dsn);
if ($_SERVER['REQUEST_URI'] === '/invoices') {
    $stmt = $GLOBALS['db']->query('SELECT * FROM invoices');
    echo json_encode($stmt->fetchAll());
}
```

## WHY

The idiomatic version places the controller where the framework expects, resolves
its repository through the container, and registers the route with the router, so
it inherits middleware, testing, and tooling. The bespoke version reinvents
routing, data access, and shared state, diverging from every other file and
forfeiting the framework's guarantees.
