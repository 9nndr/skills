---
parent-skill: eloquent-casting
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Declare casts once on the model

_An Order model stores an is_paid flag, a JSON options blob, a paid_at timestamp,
and a status column that should be a backed enum._

## GOOD

```php version=8.x
class Order extends Model
{
    protected function casts(): array
    {
        return [
            'is_paid'  => 'boolean',
            'options'  => 'array',
            'paid_at'  => 'datetime',
            'status'   => OrderStatus::class, // backed enum cast
        ];
    }
}

$order->status;            // OrderStatus enum instance
$order->is_paid;           // true (bool), not "1"
$order->options['gift'];   // array element
```

## Edge Cases

### Custom cast for a value object

_When: The conversion is reused across models (money, address)_

```php version=8.x
// in casts(): 'price' => MoneyCast::class
$order->price; // Money value object, round-trips on save
```

## BAD

```php version=8.x
// Manual conversion scattered at every call site.
$isPaid  = (bool) $order->is_paid;
$options = json_decode($order->options, true);
$status  = OrderStatus::from($order->status);
```

## WHY

The casts() method converts each attribute in one place, so the model always
exposes the right PHP type. Manual casting in controllers and views repeats the
logic, drifts between call sites, and forgets nulls or invalid JSON.
