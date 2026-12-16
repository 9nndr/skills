---
parent-skill: cqrs
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/cqrs/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A write command and a read query kept apart

_Renaming a customer is a command that returns nothing; showing the profile is a query that returns a view-shaped read model._

## GOOD

```php version=8.2
// Write side — command changes state, returns void.
final readonly class RenameCustomer
{
    public function __construct(public string $customerId, public string $newName) {}
}

final class RenameCustomerHandler
{
    public function __construct(private CustomerRepository $customers) {}

    public function handle(RenameCustomer $command): void
    {
        $customer = $this->customers->ofId(new CustomerId($command->customerId));
        $customer->rename($command->newName);
        $this->customers->add($customer);
    }
}

// Read side — query returns a view model, no writes.
final readonly class CustomerProfile
{
    public function __construct(public string $id, public string $name, public int $orderCount) {}
}

final class CustomerProfileHandler
{
    public function __construct(private ProfileReadStore $reads) {}

    public function handle(string $customerId): CustomerProfile
    {
        return $this->reads->profile($customerId);
    }
}
```

## Edge Cases

### The read model served from the same database

_When: There is no separate read store yet, only a code-level split_

```php version=8.2
final class ProfileReadStore
{
    public function profile(string $id): CustomerProfile
    {
        $row = DB::table('customers')->find($id); // read-optimized query
        return new CustomerProfile($row->id, $row->name, $row->order_count);
    }
}
```

## BAD

```php version=8.2
final class CustomerService
{
    public function rename(string $id, string $name): CustomerProfile
    {
        $customer = Customer::find($id);
        $customer->name = $name;
        $customer->save();
        return $this->buildProfile($customer); // one method writes AND reads
    }
}
```

## WHY

The good version keeps the command write-only (`RenameCustomer` returns void) and the query
read-only (`CustomerProfile` returns a view model), so each side has a model shaped for its job.
The wrong version has one method mutate state and then return a rebuilt view model, re-merging
the two responsibilities CQRS separates and defeating the pattern.
