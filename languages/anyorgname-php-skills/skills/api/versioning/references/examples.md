---
parent-skill: versioning
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/api/versioning/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Ship v2 with URI versioning and deprecate v1 with headers

_A breaking rename moves clients from v1 to v2; v1 stays live with deprecation and sunset headers._

## GOOD

```php version=8.1
// v1 kept alive, but signals deprecation + sunset
Route::prefix('v1')->group(function () {
    Route::get('/orders/{id}', [OrderV1Controller::class, 'show'])
        ->middleware(SetHeaders::class . ':Deprecation=true,Sunset=Wed\, 31 Dec 2025 23:59:59 GMT');
});

// v2 introduces the breaking rename, sharing the same domain service
Route::prefix('v2')->group(function () {
    Route::get('/orders/{id}', [OrderV2Controller::class, 'show']); // returns OrderV2Resource
});
```

## BAD

```php version=8.1
// Breaking rename applied in place — every live v1 client breaks now
Route::prefix('v1')->group(function () {
    Route::get('/orders/{id}', function (int $id) {
        $o = Order::findOrFail($id);
        // 'status' silently renamed to 'state' inside v1, no new version, no sunset
        return ['id' => $o->id, 'state' => $o->status];
    });
});
```

## WHY

The good version keeps v1 running while introducing the breaking change under v2
and signals deprecation with Deprecation/Sunset headers so clients can migrate.
The wrong version renames a field in place within v1, breaking every existing
client immediately with no version bump and no migration window.
