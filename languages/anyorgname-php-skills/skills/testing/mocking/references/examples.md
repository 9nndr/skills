---
parent-skill: mocking
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Stub a return value, mock a verified interaction

_Testing a checkout service that reads from a repository (stub) and must notify a mailer (mock)._

## GOOD

```php version=8.2
$repo = $this->createStub(OrderRepository::class);
$repo->method('find')->willReturn($order);          // stub: canned input

$mailer = $this->createMock(Mailer::class);
$mailer->expects($this->once())                     // mock: verified interaction
       ->method('sendReceipt')
       ->with($order);

$service = new Checkout($repo, $mailer);
$service->completeOrder($order->id);
```

## Edge Cases

### Stub an error path with willThrowException

_When: The unit must handle a failing collaborator_

```php version=8.2
$repo->method('find')->willThrowException(new NotFoundException());
```

### Mockery equivalent

_When: The project standardizes on Mockery_

```php version=8.2
$mailer = Mockery::mock(Mailer::class);
$mailer->shouldReceive('sendReceipt')->once()->with($order);
```

## BAD

```php version=8.2
// Over-mocking: expects() on a call we only need as a return value
$repo = $this->createMock(OrderRepository::class);
$repo->expects($this->once())->method('find')->willReturn($order);
```

## WHY

The good version stubs `find()` (we only need its return) and mocks `sendReceipt()` (the
interaction we care about), so a refactor of read paths does not break the test. The wrong
version attaches an interaction assertion to `find()`, making the test fail if the read
happens twice or not at all — an incidental detail it should not police.
