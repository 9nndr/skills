---
parent-skill: strategy-security-first
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-security-first/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Security First

## Recipe: Secure Boundary

1. Identify every point where external data enters and every secret or sensitive
field the code touches, so you know where to validate and what to redact.
   - Verify: You can name each entry boundary and each sensitive value the change handles.
2. Validate each input against an allowlist at its boundary, bind untrusted values
as parameters, escape for the output context, and redact secrets before any sink.
   - Verify: Every external value is validated before use, no untrusted value is concatenated
into code, and no secret reaches a log or error message unredacted.
