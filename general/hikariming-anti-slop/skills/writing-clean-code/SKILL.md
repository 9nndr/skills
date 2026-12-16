---
name: writing-clean-code
description: Use before writing or editing code in any language - the language-neutral rules for simplicity, naming, types, error handling, comments, structure, and tests that keep generated code from turning into slop
---

# Writing clean code

The goal is the smallest amount of code that a stranger can read top to bottom and trust. Fewer files, fewer functions, fewer layers, and names that need no lookup.

Match the surrounding codebase first. These rules apply where the codebase has no convention of its own.

## Simplicity

- Write the code the task needs today. No options, flags, hooks, or extension points for a future nobody described.
- A helper, wrapper, or abstraction earns its place with two call sites that exist now. One call site means inline it.
- An interface, base class, registry, or plugin system needs a second concrete implementation first. Write two cases, then abstract.
- Do not split a function into single-use steps to make the main flow look tidy. Sixty lines that read top to bottom beat three twenty-line functions called once each.
- Do not rebuild what the standard library or an already-installed dependency provides. Check before writing a retry loop, a deep clone, a debounce, or a date parser.
- Do not add a dependency for something the language already ships.
- Change the existing function instead of adding `processV2`, `handleNew`, or `enhanced_parse` beside it.

## Naming

- Use full words. `request`, `operation`, `sequence`, `configuration`, not `req`, `op`, `seq`, `cfg`. The exception is a short form the language community treats as the standard spelling.
- Say what the thing is and what it is measured in. `timeout_seconds`, `max_upload_bytes`, `user_ids`, not `timeout`, `limit`, `list`.
- These names carry no information and are not acceptable when a real one is known: `data`, `info`, `item`, `obj`, `value`, `result`, `temp`, `manager`, `handler`, `helper`, `util`, `processor`, `service`.
- A reader must understand a name without opening the function body. A name that only makes sense after you know the algorithm is the wrong name.
- One value keeps one name through every function it passes through. Do not let `user_id` become `id`, then `uid`, then `key`.
- Do not rename what belongs to an external contract: a wire field, a database column, a configuration key, a callee's parameter.
- Single letters are for loop indices and for math symbols that are the quantity itself.

## Types

- Every function signature states its parameter types and return type, in languages that have them.
- Name a concrete type. A reader must be able to see the fields. An untyped map passed between functions is a struct nobody wrote down.
- Do not reach for the escape hatch to make a checker quiet: no `any`, no `Object`, no `interface{}`, no unchecked cast, no suppression comment. Fix the type.
- A closed set of values is an enum or a union, not bare strings compared in five places.
- Untrusted input (decoded JSON, a request body, a file from disk) is the one place a loose type is right. Validate it once at the boundary, turn it into a concrete type, and never pass the loose value onward.
- Do not accept a parameter you do not use. Remove it and update the callers.

## Error handling

Every `try`, every null check, and every fallback must survive one question: what breaks if I delete this? If the answer is nothing, delete it.

- Handle the failures that really happen on this path. Let the unexpected ones surface with a stack trace.
- Never swallow an error. No empty catch, no catch that only logs and carries on as if the call succeeded.
- Never turn a failure into a fabricated success. Returning an empty list, a zero, or a default object when the call failed hides the bug and moves the crash somewhere harder to debug.
- Trust what your own code guarantees. No null check on a value that cannot be null, no fallback for a field the type requires, no re-validation of an argument the caller already validated.
- Do not probe for attributes or alternate field names on a type you know. A missing required field should fail loudly.
- Validate input and preconditions at the top of the function, then write the main logic.
- Catch the specific error. If a broad catch is truly needed, it re-raises or records why it is safe not to.
- Do not log an error and also rethrow it. One layer owns the report.

## Comments and documentation

- Default to no comment. Add one only where the reason behind the code cannot be recovered from the code.
- A comment explains why, in one line. It never narrates what the next line does.
- No process residue: no `// FIXED`, `// NEW`, `// Step 1`, `// changed per review`, no section banners, no TODO without a ticket.
- No conversation residue. The code does not know about the prompt: no "as requested", "updated to handle the edge case", "now uses the new API".
- Documentation comments are one to three lines and add something the signature does not. `@param name the name` is noise.
- No emoji in code, comments, log lines, or commit messages unless the repository already uses them.
- Keep license headers and upstream attribution as they are.

## Structure

- No dead code: no unreachable branch, no commented-out block, no unused parameter, no stub kept for later.
- No compatibility shim, deprecated alias, or re-export for a caller that does not exist.
- Imports go at the top of the file. An import inside a function to dodge a cycle or a slow load hides the dependency. Fix the cycle.
- Importing a library module has no side effects. Environment changes and global setup belong in the entry point.
- Split a file when it grows past what one sitting can hold, around 400 lines. Merge a file that holds one small function used once.
- Related functions live together. One concern per file does not mean one function per file.

## Configuration and constants

- No hardcoded URL, hostname, absolute path, or credential. Required deployment values come from validated configuration and have no machine-specific default.
- A number with a meaning gets a name. A measured number gets a name and where it was measured.
- A default is written once, at the layer that owns the decision, and passed down. Lower layers take it as a required parameter.
- Use the configuration mechanism the repository already has. Do not add a second one.

## Logging

- Use the logger the repository uses. No stray `print` or `console.log` left from debugging.
- Messages are short and carry the identifiers needed to find the event. The level says the severity, so no `[INFO]` or `ERROR:` typed into the text.

## Tests

Every test answers one question: which future change to the code turns this red? If only an edit to the test itself would, delete the test.

- A test exists because a bug happened, because a property must hold (a boundary, an invariant, an ordering, a round trip), or because some bookkeeping is easy to forget.
- These do not belong: a constant read back, an expected value that copies the formula from the code, a check of the language or a library, a case that only exercises its own mock.
- Test the public contract, inputs to outputs. A refactor that keeps behaviour should not break a test.
- Mock only slow or external boundaries, and still assert on a result, a state change, or an error.
- One strong case beats five weak ones. Fold repeated cases into one table and keep a row only if it guards a failure no other row guards.
- Never weaken a test to make it pass. No deleted assertion, no stubbed code under test, no widened tolerance without a measurement.
- A new case goes next to the suite that already covers the unit, not into a new file.

## The diff

- The diff contains what the task needs and nothing else. No reformatting, renaming, or reordering of code you were not asked to touch.
- No leftover files: no `SUMMARY.md`, no `notes.txt`, no backup copy, no scratch script.
- Run the repository's formatter, linter, and tests before calling the change done.

## Before you finish

Read your own diff as a reviewer who has never seen the task.

1. Can any function, file, parameter, or option be deleted with the behaviour unchanged?
2. Does every name say what it holds without the body?
3. Does every `try`, null check, and default answer "what breaks if I delete this?"
4. Does every comment say something the code cannot?
5. Would each test fail for a real regression?
