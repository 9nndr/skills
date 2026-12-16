---
parent-skill: queues
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A reliable queued job with bounded retries and failure handling

_A queued job calls a flaky external API and must retry safely, avoid duplicates, and alert on final failure._

## GOOD

```php version=8.2
final class SyncInvoice implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public int $tries = 5;
    public int $timeout = 60;              // must stay below retry_after
    public array $backoff = [10, 30, 120]; // exponential-ish backoff

    public function __construct(public int $invoiceId) {}  // pass an id, not the model graph

    public function handle(BillingGateway $gateway): void
    {
        $invoice = Invoice::findOrFail($this->invoiceId); // reload fresh state
        $gateway->push($invoice);
    }

    public function failed(\Throwable $e): void
    {
        report($e);                         // alert on final failure
    }
}
```

## Edge Cases

### Prevent duplicate concurrent runs for the same invoice

_When: The same invoice can be dispatched rapidly and must not sync twice at once_

```php version=8.2
final class SyncInvoice implements ShouldQueue, ShouldBeUnique
{
    public function uniqueId(): string { return (string) $this->invoiceId; }
    public function uniqueFor(): int { return 300; }
}
```

## BAD

```php version=8.2
final class SyncInvoice implements ShouldQueue
{
    // no $tries: a poison message retries forever and blocks the queue
    public function __construct(public Invoice $invoice) {} // heavy graph serialized onto the queue

    public function handle(): void
    {
        (new BillingGateway())->push($this->invoice); // newed up, not injected; no failure handling
    }
}
```

## WHY

The good job bounds retries with `$tries` and `$backoff`, keeps `$timeout` below
`retry_after` to avoid duplicate execution, passes an id instead of a serialized
model graph, injects its dependency, and alerts via `failed()`. The wrong version
can retry a poison message forever, bloats the payload, and swallows failures.
