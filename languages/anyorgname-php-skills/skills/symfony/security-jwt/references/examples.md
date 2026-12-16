---
parent-skill: security-jwt
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Stateless JWT firewall with keys from env

_Secure a Symfony API statelessly with LexikJWTAuthenticationBundle, keeping keys and TTL configured the safe way._

## GOOD

```php version=8.2
// config/packages/lexik_jwt_authentication.php
return static function (LexikJWTAuthenticationConfig $jwt): void {
    $jwt->secretKey('%env(resolve:JWT_SECRET_KEY)%');
    $jwt->publicKey('%env(resolve:JWT_PUBLIC_KEY)%');
    $jwt->passPhrase('%env(JWT_PASSPHRASE)%'); // never a literal
    $jwt->tokenTtl(900);                       // 15 minutes, short-lived
};
```

## Edge Cases

### Firewall wiring in security.yaml

_When: You need the login and api firewalls in the right order_

```yaml version=6.4
firewalls:
    login:
        pattern: ^/api/login
        stateless: true
        json_login:
            check_path: /api/login_check
    api:
        pattern: ^/api
        stateless: true
        jwt: ~
```

### Adding a non-sensitive claim

_When: You want roles or a tenant id in the payload_

```php version=8.2
#[AsEventListener(event: 'lexik_jwt_authentication.on_jwt_created')]
public function onJwtCreated(JWTCreatedEvent $event): void
{
    $event->setData([...$event->getData(), 'tenant' => $this->tenant->id()]);
}
```

## BAD

```php version=8.2
return static function (LexikJWTAuthenticationConfig $jwt): void {
    $jwt->passPhrase('hunter2');   // hardcoded secret in committed config
    $jwt->tokenTtl(2592000);       // 30-day, unrevocable access token
};
// ...and the api firewall placed above the login firewall, so the
// token endpoint itself demands a token nobody can obtain yet.
```

## WHY

The good config loads keys and passphrase from the environment, uses a short TTL, and
keeps the login firewall reachable, so a leaked token expires fast and secrets stay
out of the repo. The wrong config commits the passphrase, issues a 30-day
unrevocable token, and orders the firewalls so login is unreachable.
