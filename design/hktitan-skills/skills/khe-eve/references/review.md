---
title: review
summary: The brief for a fresh-eye reviewer of an eve change, what to hand over, and the format of the reply.
---

# Review

A second reviewer gets the evidence and the gold, never your reasons. A reviewer who reads why a tool has no approval agrees that it needs none.

## Give the reviewer

- The request, in the user's words.
- The diff, or the changed files under `agent/` and `evals/`.
- The output of each step of the loop in [verifying](verifying.md): the gate's full output with its warnings, the typecheck and build exit lines, the stream of the turn (`turn.ndjson`), the eval run.
- The closest gold example from `examples/`.
- These questions:
  1. "For every way this agent changes something outside its own process, what stops it happening twice, and who was asked first?"
  2. "Who can reach this agent once it is deployed, and what can that caller make it do?"
  3. "Which line of the evidence shows that a turn using this change completed?"

Do not hand over the handover's reasons for a warning left in place. The reviewer judges each warning from the code.

Run the reviewer on a different model from the one that built the change when one is available. The reviewer runs the gate itself and never accepts a pasted `passed`.

## The reply

```text
Change: <one line>
Reviewed: <commit, or working tree at the time>
Verdict: proven | unproven | unsafe
Findings:
- [important | nit | pre-existing] <the fault> | <evidence: file, line, event or output> | <the fix>
Not verified: <what the reviewer could not run>
```

`proven` needs a settled turn in the evidence. With no model credential the best verdict is `unproven`, with the steps that did pass. `unsafe` is any effect with no gate or no key, or any route with no authenticator, whatever the tests say.

Fix every important finding, run the loop again, and review again with a fresh reviewer after an `unsafe`. A verdict counts only for the commit or tree it named.
