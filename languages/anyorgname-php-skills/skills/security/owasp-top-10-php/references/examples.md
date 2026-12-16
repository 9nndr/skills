---
parent-skill: owasp-top-10-php
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Server-side object authorization versus trusting the client

_An endpoint returns an invoice by id for the logged-in user; the fix illustrates
A01 Broken Access Control done right versus wrong._

## GOOD

```php version=8.2
// A01: authorize the object server-side, deny by default.
$invoice = $invoices->find((int) $request->get('id'));
if ($invoice === null || $invoice->userId !== $currentUser->id) {
    http_response_code(403);            // do not reveal existence
    exit;
}
// A02: passwords are hashed elsewhere with password_hash(); A03: this query is
// parameterized inside the repository. Only now return the object.
echo json_encode($invoice->toArray());
```

## Edge Cases

### A03 — reflect user input safely to stop XSS

_When: Echoing a user-supplied value into an HTML page_

```php version=8.2
echo '<p>Hello, ' . htmlspecialchars($name, ENT_QUOTES, 'UTF-8') . '</p>';
```

### A10 — validate an outbound URL's resolved IP before fetching

_When: The server must fetch a user-supplied URL_

```php version=8.2
$host = parse_url($url, PHP_URL_HOST);
$ip = gethostbyname($host);
if (!filter_var($ip, FILTER_VALIDATE_IP, FILTER_FLAG_NO_PRIV_RANGE | FILTER_FLAG_NO_RES_RANGE)) {
    throw new RuntimeException('blocked SSRF target');
}
```

## BAD

```php version=8.2
// A01 broken access control: no ownership check — any logged-in user reads any
// invoice by changing the id (IDOR).
$invoice = $invoices->find((int) $request->get('id'));
echo json_encode($invoice->toArray());
```

## WHY

The good version enforces authorization on the object itself and denies by default,
so a user cannot read another tenant's invoice by swapping the id; it also relies on
hashed passwords (A02) and parameterized queries (A03), and the edge cases show
output encoding (A03/XSS) and SSRF destination validation (A10). The wrong version
fetches by id with no ownership check — the classic IDOR that makes A01 Broken
Access Control the top OWASP risk — exposing every user's data.
