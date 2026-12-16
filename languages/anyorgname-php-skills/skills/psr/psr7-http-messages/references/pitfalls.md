---
parent-skill: psr7-http-messages
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PSR-7 HTTP Messages

## Reading a body stream twice without rewinding

Reading the body once and then reading again without rewinding returns an empty string the second time.

**Why:** The stream pointer sits at the end after the first read, so a second consumer (logging,
validation) sees no content and silently mishandles the request.

**Fix:** Rewind the stream before each full read, or read once and cache the string for reuse.

## Discarding the result of a with* mutator

Calling `$response->withHeader(...)` without capturing the return value has no visible effect.

**Why:** PSR-7 messages are immutable, so the original object is unchanged and the header,
status, or body you set is lost.

**Fix:** Reassign the returned instance, e.g. `$response = $response->withHeader('Content-Type', 'application/json')`.

## Reaching around the request into superglobals

Reading `$_GET` or `$_POST` directly inside a PSR-7 handler bypasses the immutable request and any middleware that modified it.

**Why:** Middleware may have sanitized, replaced, or added attributes to the request, so raw
superglobals can carry stale or unsanitized values that skip the pipeline.

**Fix:** Read all input from the injected `ServerRequestInterface` so middleware transformations are honored.
