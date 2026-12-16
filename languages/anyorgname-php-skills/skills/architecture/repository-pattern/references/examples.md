---
parent-skill: repository-pattern
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/repository-pattern/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A domain-owned repository over an ORM

_The domain persists and finds Customer aggregates through an interface it owns; the ORM detail lives in the implementation._

## GOOD

```php version=8.2
// Domain layer — owns the contract.
interface CustomerRepository
{
    public function add(Customer $customer): void;

    public function ofId(CustomerId $id): ?Customer;
}

// Infrastructure — maps rows to aggregates.
final class EloquentCustomerRepository implements CustomerRepository
{
    public function add(Customer $customer): void
    {
        CustomerRow::updateOrCreate(
            ['id' => (string) $customer->id()],
            ['name' => $customer->name()],
        );
    }

    public function ofId(CustomerId $id): ?Customer
    {
        $row = CustomerRow::find((string) $id);
        return $row ? new Customer($id, $row->name) : null;
    }
}
```

## Edge Cases

### An in-memory repository for tests

_When: A use-case test needs persistence with no database_

```php version=8.2
final class InMemoryCustomerRepository implements CustomerRepository
{
    /** @var array<string, Customer> */
    private array $store = [];

    public function add(Customer $customer): void
    {
        $this->store[(string) $customer->id()] = $customer;
    }

    public function ofId(CustomerId $id): ?Customer
    {
        return $this->store[(string) $id] ?? null;
    }
}
```

## BAD

```php version=8.2
final class CustomerService
{
    public function rename(int $id, string $name): void
    {
        $row = CustomerRow::find($id); // ORM reached from the service
        $row->name = $name;            // no aggregate, no invariants
        $row->save();                  // query logic scattered across callers
    }
}
```

## WHY

The good version routes all Customer persistence through the `CustomerRepository` interface,
so the same use cases run against Eloquent in production and an in-memory fake in tests, and
mapping lives in one place. The wrong version calls the ORM directly from a service, so there
is no aggregate, invariants are bypassed, and query logic leaks across every caller.
