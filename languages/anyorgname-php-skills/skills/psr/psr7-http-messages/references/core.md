---
parent-skill: psr7-http-messages
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PSR-7 HTTP Messages

## Access headers case-insensitively and as arrays

Read headers with `getHeaderLine()` or `getHeader()`, which are case-insensitive and
return every value, rather than assuming a single value or an exact case.

**Why:** HTTP headers are case-insensitive and can repeat, so treating them as a single
case-sensitive string drops values and misses headers sent with different casing.

## Rewind a body stream before reading it in full

Before reading a body with `getContents()`, rewind the stream (or use `(string) $body`)
when a previous consumer may have advanced the pointer.

**Why:** A StreamInterface is a cursor; if code already read part of it, `getContents()` returns
only the remainder, so an un-rewound read yields a truncated or empty body.
