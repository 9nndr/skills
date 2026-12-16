---
name: removing-slop
description: Use when asked to clean up, simplify, or de-slop existing code - removes dead code, needless layers, dishonest error handling, and noise comments in small behaviour-preserving steps
---

# Removing slop

Cleanup is a refactor: behaviour stays the same and the code gets smaller. The risk is that a guard that looked pointless was holding something up, so every step is small and checked.

## Before changing anything

1. Load `anti-slop:writing-clean-code` and the skill for the language.
2. Agree on the scope with the user: which files or which module. Cleanup has no natural end, so the boundary is set up front.
3. Run the tests and record the result. If they fail before you start, say so and stop until the user decides what to do.
4. If the code in scope has no tests, tell the user. Removing error handling or merging layers without tests is a guess.

## Order of work

Work from the safest removals to the riskiest. Finish one category across the scope before starting the next, and run the tests after each.

1. **Noise.** Narrating comments, banners, process markers, commented-out code, leftover debug output. Behaviour cannot change.
2. **Dead code.** Unused functions, parameters, imports, options, and files. Search the whole repository for callers, including dynamic lookups, reflection, configuration files, and public exports.
3. **Needless layers.** Inline single-use helpers and wrappers. Delete interfaces with one implementation. Merge tiny files.
4. **Types.** Replace escape-hatch types and untyped maps with concrete types. The checker now does work that runtime guards were doing.
5. **Error handling.** Remove swallowed errors, fabricated defaults, and impossible checks. This step changes what callers see when things fail, so it goes last and gets the most care.
6. **Names.** Rename vague locals and private functions. Leave anything that is part of an external contract.

## Rules for each step

- For every guard you delete, read the code that guarantees it is unneeded. If you cannot find the guarantee, keep the guard.
- A removed `catch` means failures now propagate. Check that some caller is prepared for that, and tell the user about the change in behaviour.
- Do not touch public APIs, wire formats, database schemas, or configuration keys without asking.
- Do not rewrite. If a function needs a different algorithm, that is a separate task.
- One category per commit, so a regression can be bisected to a kind of change.
- Tests that cannot fail are slop too, but delete them in their own step and name the regression each one would have let through. If you can name one, keep the test.

## When to stop

Stop and report when the next removal needs a decision that is not yours: a public API, a behaviour change a caller might rely on, or a scope that keeps growing.

## Report

Say what was removed by category, the line count before and after, the test result, and every place where failure behaviour changed. List what you found and deliberately left alone, with the reason.
