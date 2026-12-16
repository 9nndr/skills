---
parent-skill: refactoring
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Refactoring Smells

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
For the smell you found, is the affected code on a hot path (frequently executed or
business-critical) and is it currently covered by tests?

├── Cold or rarely executed path: → Lower ROI — record the finding with reduced impact so it does not crowd out hot-path work;
if the code is also unreachable, reclassify it as dead code and propose deletion.

├── Hot path but already tested: → High ROI, lower risk — the tests are a safety net. Emit a finding whose remediation is
the concrete refactor (extract class, break cycle, dedupe) with the existing suite as the guard.

└── Hot path and untested: → Highest ROI — this is the danger zone. Emit a high-severity finding whose remediation
is add characterization tests first, then refactor; never refactor untested hot code blind.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Untested hot paths (missing tests on critical code) | Frequently executed or revenue-critical code has no test coverage and any refactor<br>would be flying blind. | The path is cold and rarely exercised, so the cost of characterization tests<br>outweighs the risk it protects against. |
| 2 | God classes and circular dependencies | A few large classes or a dependency cycle concentrate change risk and block testing<br>or reuse across the module. | The class is large but stable, single-responsibility in practice, and rarely changes,<br>so splitting it buys little. |
| 3 | Copy-paste duplication of business logic | The same logic is duplicated across files and has already drifted, so a bug fixed in<br>one copy silently persists in the others. | The duplication is incidental (boilerplate, generated code) and extracting it would<br>add a leaky abstraction with no real reuse. |
| 4 | Dead or unreachable code | Static analysis and usage search confirm code is never called, so deleting it shrinks<br>the surface area with almost no behavioral risk. | The code is reachable only via dynamic dispatch, reflection, or framework magic that<br>the analyzer cannot see, so deletion could break runtime behavior. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Two or more classes, namespaces, or modules reference each other in a cycle so none<br>can be loaded, tested, or reasoned about in isolation. | Emit an AUD-REFACTOR finding citing both ends of the cycle as evidence; remediation is<br>to break it by introducing an interface, event, or a shared lower-level abstraction. | A dependency graph tool reports no cycle through the named nodes and each participant<br>compiles and unit-tests standalone. |
| A method, class, or branch is never referenced by static analysis, has no callers in a<br>repo-wide search, and is not registered via config, routes, or DI. | Emit a low-risk AUD-REFACTOR finding with the path:line and the absence-of-callers as<br>evidence; remediation is deletion after confirming no dynamic or reflective use. | Grep and a static analyzer both report zero references and the test suite plus a smoke<br>run pass with the code removed. |
| A copy-paste detector (phpcpd, PHPStan, or an equivalent) reports a clone block of<br>meaningful business logic repeated across two or more files. | Emit an AUD-REFACTOR finding listing every clone location as evidence; remediation is to<br>extract the logic into one shared method or class the copies then call. | The detector reports the clone resolved and a bug fix now applies in a single place with<br>all call sites still passing their tests. |
| A class exceeds ~500 lines or ~20 methods, mixes several responsibilities, and is<br>imported across many unrelated call sites. | Emit an AUD-REFACTOR finding with the class path:line as evidence; remediation is to<br>extract cohesive collaborators behind interfaces, one responsibility at a time. | Each extracted class has a single reason to change and the original shrinks below the<br>size threshold without behavior changes (tests stay green). |
| Coverage data or inspection shows a frequently executed, business-critical code path has<br>no unit or feature tests guarding its behavior. | Emit a high-severity AUD-REFACTOR finding citing the path:line and the coverage gap;<br>remediation is add characterization tests first, then any structural refactor. | Coverage now includes the path and the characterization tests fail if the observed<br>behavior changes, so a later refactor is guarded. |
