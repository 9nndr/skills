---
description: Audit existing schema, migrations, or SQL against the database-design skill
argument-hint: "[file, directory, or diff to review — defaults to the current git diff]"
---

Review the target below for database-design correctness, integrity, performance, and
operational safety, using the **database-design** skill as the rubric.

**Target:** $ARGUMENTS

If no target is given above, review the current working changes (`git diff`, or staged
changes if the working tree is clean); if this isn't a git repo, ask what to review.

## How to run the review

1. **Load the skill.** Read `SKILL.md` and follow its **"Reviewing existing code"**
   workflow. Open the matching `references/*.md` for any area you're judging — don't
   review indexing from memory when `references/indexing-and-performance.md` exists.
2. **Establish the engine.** State the target engine and version (Postgres vs.
   MySQL/InnoDB) before giving engine-specific findings — many depend on it. If it's not
   evident from the code, ask or state your assumption.
3. **Walk the five phases as checks** — model → constrain → index → query → operate —
   exactly as the skill's review section lays out. Tie every finding to a real line in
   the target, not generic advice.
4. **Cross-check `references/antipatterns.md`** before finishing.

## Output

Group findings by severity, most serious first:

- **🔴 Correctness / integrity** — missing keys or constraints, wrong data types,
  unsafe migrations, `NULL`/three-valued-logic bugs.
- **🟠 Performance** — missing or misordered indexes, N+1s, seq scans on big tables,
  non-sargable predicates, deep `OFFSET` pagination.
- **🟡 Style / consistency** — naming, conventions, minor smells.

For each finding give: **location**, **what's wrong**, **why it bites**, **the concrete
fix** (with SQL where useful), and **the reference** that backs it. If a phase is clean,
say so briefly rather than padding. End with a one-line verdict: ship, ship-with-fixes,
or needs-rework.
