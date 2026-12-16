---
parent-skill: security
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Security Audit

## Flagging placeholder secrets in examples

A secret scan that flags `password=example` in `.env.example`, test fixtures, or
documentation raises noisy false positives for values that were never real.

**Why:** Placeholder credentials are not exposures, and reporting them wastes rotation effort and dilutes real findings.

**Fix:** Exclude `*.example`, fixtures, and docs, and confirm a hit looks like a live credential
(real format, real host) before raising a high-severity finding.

## Flagging ORM calls as injection

Reporting every query that touches `$_GET` as SQL injection ignores that ORM and
query-builder methods bind parameters by default, producing false positives.

**Why:** Over-reporting safe ORM usage buries the real raw-SQL injections and erodes trust in the audit.

**Fix:** Only raise an injection finding when input reaches raw SQL (`DB::raw`, `whereRaw`,
string-concatenated queries, `mysqli_query` with interpolation); bound ORM calls are safe.

## Assuming a deleted secret is safe

Treating a secret as resolved because it was removed from the working tree ignores
that it still lives in git history and any clone, fork, or backup.

**Why:** A committed secret is compromised the moment it is pushed; deletion does not rotate or revoke it.

**Fix:** Mark the finding remediation as "rotate the credential" (and scrub history), not
"delete the file", and rate severity by the secret's blast radius.
