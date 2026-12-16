---
name: psr7-http-messages
description: >-
  Model HTTP requests and responses with the PSR-7 interfaces — immutable message objects, streams,
  URIs, and interoperable middleware. Use when the user needs to represent an HTTP request or
  response with interfaces that work across frameworks and libraries; the user is writing middleware
  that receives a request and returns a response, or that decorates either; the user needs to read
  or write an HTTP message body represented as a PSR-7 StreamInterface. Keywords: psr, psr7, http,
  request, response, immutability.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: psr
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  tags:
    - psr
    - psr7
    - http
    - request
    - response
    - immutability
    - framework
    - dto
    - interoperability
    - stream
    - body
    - superglobal
  related:
    - php/value-objects
    - psr/psr4-autoloading
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PSR-7 HTTP Messages

## When to use

- The user needs to represent an HTTP request or response with interfaces that work across frameworks and libraries.
- The user is writing middleware that receives a request and returns a response, or that decorates either.
- The user needs to read or write an HTTP message body represented as a PSR-7 StreamInterface.

## When NOT to use

- Do not force PSR-7 into an app that only ever uses one framework's native request and response objects and needs no interop.
- Do not wrap purely internal domain data in PSR-7 messages just to move it between in-process services.

## Core guidance

- **Treat messages as immutable and use the returned copy** — PSR-7 messages are immutable, so every `with*()` method returns a new instance; always
assign and use the returned object rather than the original.
- **Read incoming input through ServerRequestInterface** — For inbound requests, read query, parsed body, uploaded files, and attributes through
`ServerRequestInterface` accessors instead of touching PHP superglobals directly.
- **Create messages through PSR-17 factories** — Construct requests, responses, streams, and URIs through the PSR-17 factory
interfaces rather than instantiating a specific vendor's classes directly.

## Quick recipe

1. Read the body via `(string) $request->getBody()`, decode it, and validate the shape
before use. (verify: A malformed or missing field is rejected before any domain logic runs)
2. Create a response from the PSR-17 factory, write the encoded JSON to its stream, and
set the content type with `withHeader()`, capturing each returned instance. (verify: The response has a 200 status and a `Content-Type: application/json` header)
3. Return the fully built `ResponseInterface` from the handler so the emitter sends headers, status, and body. (verify: The client receives the JSON payload with the expected status and no duplicated headers)

## Best practices

- Read headers with `getHeaderLine()` or `getHeader()`, which are case-insensitive and
return every value, rather than assuming a single value or an exact case
- Before reading a body with `getContents()`, rewind the stream (or use `(string) $body`)
when a previous consumer may have advanced the pointer

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Type-hinting a concrete implementation class | Binding to a concrete class defeats the interoperability of PSR-7 and blocks swapping the implementation. | Type-hint `RequestInterface`, `ResponseInterface`, or `ServerRequestInterface` so any conformant implementation is accepted. |
| Echoing output instead of returning a response | Direct output bypasses the response object, so middleware cannot inspect or modify the result and the emitter loses control of headers and status. | Write the body to the response's stream and return a `ResponseInterface` for the emitter to send. |
| Trying to mutate a PSR-7 message in place | PSR-7 guarantees immutability so shared references stay safe; in-place mutation would break that contract and other holders of the message. | Use the `with*()` methods and reassign the returned copy to apply a change. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Reading a body stream twice without rewinding** — Reading the body once and then reading again without rewinding returns an empty string the second time. Fix: Rewind the stream before each full read, or read once and cache the string for reuse.
2. **Discarding the result of a with* mutator** — Calling `$response->withHeader(...)` without capturing the return value has no visible effect. Fix: Reassign the returned instance, e.g. `$response = $response->withHeader('Content-Type', 'application/json')`.
3. **Reaching around the request into superglobals** — Reading `$_GET` or `$_POST` directly inside a PSR-7 handler bypasses the immutable request and any middleware that modified it. Fix: Read all input from the injected `ServerRequestInterface` so middleware transformations are honored.

## Version notes

- **PSR-17 factories complement PSR-7** (PHP >=7.4) — PSR-17 defines the factory interfaces for creating PSR-7 objects, and PSR-15 defines
middleware and request handlers on top of PSR-7; use them together for portable code.

## Security

- **Validate and bound request input from PSR-7 messages** — Treat everything read from a `ServerRequestInterface` (query, parsed body, headers,
uploaded files) as untrusted: validate types, enforce size limits, and never trust the
client-supplied Content-Length or filename.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/psr/psr7-http-messages.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/value-objects](../../php/value-objects/SKILL.md), [psr/psr4-autoloading](../../psr/psr4-autoloading/SKILL.md)  

<!-- graph-fragment: graph/fragments/psr/psr7-http-messages.yaml -->
