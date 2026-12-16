---
name: code-review
description: "PR review checklist — correctness, security, performance, tests."
homepage: https://yepapi.com/skills/code-review
metadata:
  tags: [code-review, pr, review, quality]
---

# Code Review

## Rules

- Review for correctness first, style second
- Check: does it do what the PR says it does?
- Check: are there edge cases not handled?
- Check: are there security implications? (auth, injection, XSS)
- Check: are there performance implications? (N+1 queries, missing indexes)
- Check: is it tested? Do the tests actually test the behavior?
- Constructive feedback: suggest alternatives, don't just criticize
- Approve if it's good enough — don't block on nitpicks
