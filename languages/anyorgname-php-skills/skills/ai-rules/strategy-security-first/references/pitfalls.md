---
parent-skill: strategy-security-first
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-security-first/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Security First

## Relying on a blocklist of bad values

Filtering out a fixed list of known-bad strings or characters lets any unlisted
variant through.

**Why:** Attackers trivially find encodings and cases the blocklist missed, so the filter
gives a false sense of safety.

**Fix:** Validate against an allowlist of what is permitted, and escape or parameterize
for the target context instead of stripping bad input.

## Secrets leaking through exception traces

Passing a secret as a function argument can leak it into an exception stack trace
or debug dump when that function throws.

**Why:** Stack traces capture argument values and are often logged verbatim, so the secret
ends up in the log even though no code logged it on purpose.

**Fix:** Wrap secrets in an opaque value object whose string form is redacted, and never
interpolate a raw secret into an error message.

## Validating after the value has already been used

Validating external data only after it has already been used in a query, path, or
command leaves the dangerous operation exposed.

**Why:** The check runs too late to matter; the injection or traversal has already
happened by the time the validation fails.

**Fix:** Validate at the boundary before the value is used anywhere, and reject invalid
data before any downstream operation runs.
