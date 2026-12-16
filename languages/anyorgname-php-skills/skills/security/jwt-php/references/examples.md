---
parent-skill: jwt-php
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Pinned verification versus trusting the token header

_An API authenticates requests by verifying a bearer JWT issued with HS256 using
firebase/php-jwt._

## GOOD

```php version=8.2
use Firebase\JWT\JWT;
use Firebase\JWT\Key;

$secret = getenv('JWT_SECRET'); // 32+ random bytes, from the environment

// Issue a short-lived token.
$now = time();
$token = JWT::encode([
    'sub' => $userId,
    'iat' => $now,
    'exp' => $now + 900,          // 15 minutes
    'jti' => bin2hex(random_bytes(16)),
], $secret, 'HS256');

// Verify: algorithm pinned, signature + exp enforced, fail closed.
try {
    $claims = JWT::decode($bearer, new Key($secret, 'HS256'));
} catch (\Throwable $e) {
    http_response_code(401);
    exit; // any error -> unauthenticated
}
if (isRevoked($claims->jti)) {   // jti blocklist for revocation
    http_response_code(401);
    exit;
}
$userId = $claims->sub;           // read claims only after verification
```

## Edge Cases

### RS256 verification uses only the public key

_When: A separate service must verify tokens it cannot mint_

```php version=8.2
use Firebase\JWT\JWT;
use Firebase\JWT\Key;

// Issuer signs with the private key.
$jwt = JWT::encode($claims, $privateKey, 'RS256');
// Verifier holds only the public key; algorithm pinned to RS256.
$verified = JWT::decode($jwt, new Key($publicKey, 'RS256'));
```

### Allow small clock leeway instead of disabling exp

_When: Issuer and verifier clocks drift slightly_

```php version=8.2
use Firebase\JWT\JWT;
JWT::$leeway = 60; // tolerate 60s skew; do NOT turn off exp checks
```

## BAD

```php version=8.2
// Trusts attacker-controlled data: reads claims WITHOUT verifying,
// then "verifies" using the token's own alg header.
[$h, $payload, $sig] = explode('.', $bearer);
$claims = json_decode(base64_decode($payload), true);
$userId = $claims['sub'];         // already trusting unverified input

$header = json_decode(base64_decode($h), true);
JWT::decode($bearer, new Key($secret, $header['alg'])); // alg from header -> alg=none / confusion
```

## WHY

The good version pins the algorithm, so a forged `alg=none` or an HMAC/RSA
confusion token fails verification; it enforces `exp`, fails closed on any
exception, checks a `jti` blocklist for revocation, and reads claims only from the
verified result. The wrong version reads `sub` from the unverified, base64-decoded
payload — trusting raw attacker input — and then verifies with the algorithm taken
from the token's own header, which lets an attacker downgrade to `none` or exploit
RS256/HS256 confusion and impersonate any user.
