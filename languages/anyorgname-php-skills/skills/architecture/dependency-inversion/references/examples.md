---
parent-skill: dependency-inversion
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A policy depending on an abstraction it owns

_A notification policy needs to send mail; it depends on a Mailer interface it owns, and the SMTP detail implements that interface._

## GOOD

```php version=8.2
// High-level policy owns the abstraction.
interface Mailer
{
    public function send(string $to, string $body): void;
}

final class NotifyUser
{
    public function __construct(private Mailer $mailer) {}

    public function welcome(string $email): void
    {
        $this->mailer->send($email, 'Welcome aboard!');
    }
}

// Low-level detail implements the policy's contract.
final class SmtpMailer implements Mailer
{
    public function __construct(private SmtpClient $client) {}

    public function send(string $to, string $body): void
    {
        $this->client->deliver($to, $body);
    }
}
```

## Edge Cases

### A fake mailer injected in a test

_When: A unit test verifies the welcome flow with no real SMTP_

```php version=8.2
final class FakeMailer implements Mailer
{
    /** @var list<array{string, string}> */
    public array $sent = [];

    public function send(string $to, string $body): void
    {
        $this->sent[] = [$to, $body];
    }
}
```

## BAD

```php version=8.2
final class NotifyUser
{
    public function welcome(string $email): void
    {
        $mailer = new SmtpMailer(new SmtpClient()); // concrete, hardwired
        $mailer->send($email, 'Welcome aboard!');   // cannot be faked or swapped
    }
}
```

## WHY

The good version has `NotifyUser` depend on the `Mailer` abstraction it owns, so `SmtpMailer`
in production and `FakeMailer` in tests both satisfy the same contract and the wiring choice
lives at the composition root. The wrong version constructs `SmtpMailer` inline, freezing the
implementation, hiding the dependency, and making the policy impossible to test without SMTP.
