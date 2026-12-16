---
name: tdd
description: "Test-first, red-green-refactor, integration over unit tests."
homepage: https://yepapi.com/skills/tdd
metadata:
  tags: [testing, tdd, integration, vitest]
---

# Test-Driven Development

## Rules

- Write the test FIRST, then the implementation
- Red → Green → Refactor cycle: failing test → minimal passing code → clean up
- Integration tests over unit tests for vibe-coded apps — test behavior, not implementation
- Test file next to source: `feature.ts` + `feature.test.ts`
- Descriptive test names: `"should return 404 when user not found"` not `"test1"`
- One assertion per test when possible — multiple assertions obscure failures
- Mock external dependencies (APIs, databases) — never mock internal functions
- Run tests before committing — CI should reject failing tests
