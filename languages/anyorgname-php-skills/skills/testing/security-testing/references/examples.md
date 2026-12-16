---
parent-skill: security-testing
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A real security test versus a false-comfort test

_Testing a "view invoice" endpoint. The good tests assert both the deny path and that
a denied body leaks nothing, plus a data-driven injection check; the wrong test only
proves the happy path and the request "worked"._

## GOOD

```php version=8.2
it('denies another user and leaks no data', function () {
    $owner = User::factory()->create();
    $other = User::factory()->create();
    $invoice = Invoice::factory()->for($owner)->create(['total' => 4200]);

    // unauthenticated -> 401
    $this->getJson("/invoices/{$invoice->id}")->assertStatus(401);

    // wrong user -> 403 AND no leak of the amount
    $this->actingAs($other)
        ->getJson("/invoices/{$invoice->id}")
        ->assertStatus(403)
        ->assertJsonMissing(['total' => 4200]);
});

it('neutralises injection payloads', function (string $payload) {
    $owner = User::factory()->create();

    $this->actingAs($owner)
        ->getJson('/invoices?search=' . urlencode($payload))
        ->assertStatus(200)
        ->assertJsonCount(0, 'data');   // payload matched nothing, was not executed
})->with([
    "' OR 1=1 --",
    '<script>alert(1)</script>',
    '../../etc/passwd',
]);
```

## Edge Cases

### Assert 429 with Retry-After on rate limit

_When: An endpoint is rate limited and must return 429_

```php version=8.2
it('rate limits after the cap', function () {
    RateLimiter::clear('login|127.0.0.1');
    foreach (range(1, 6) as $i) {
        $res = $this->postJson('/login', ['email' => 'a@b.c', 'password' => 'x']);
    }
    $res->assertStatus(429)->assertHeader('Retry-After');
});
```

## BAD

```php version=8.2
it('lets a user view an invoice', function () {
    $user = User::factory()->create();
    $invoice = Invoice::factory()->for($user)->create();

    // only the happy path — no deny test, no leak check
    $this->actingAs($user)
        ->getJson("/invoices/{$invoice->id}")
        ->assertStatus(200);

    // "injection" test that proves nothing
    $this->actingAs($user)
        ->getJson("/invoices?search=' OR 1=1 --")
        ->assertStatus(200);   // 200 is expected even if injection executed
});
```

## WHY

The good tests cover the deny path (401 and 403), assert the forbidden body leaks no
data, and drive injection from a payload dataset asserting the safe effect (no rows
returned), so a broken policy or a raw query fails CI. The wrong test only checks the
authorized 200 and asserts a 200 for an injection payload, which passes whether or
not the app is vulnerable — false comfort.
