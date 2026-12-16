---
parent-skill: custom-rules
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: PHPStan Custom Rules

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Can a higher analysis level or an existing extension already enforce the check, and
if not, does the check depend on facts from a single node or from the whole
codebase?

├── The check needs data from many files: → use a Collector to gather per-node data plus a companion Rule that reads all
collected data — the only way to reason across files (e.g. unused public methods).

├── A built-in level or extension already covers it: → raise the analysis level or install the existing extension — no custom code to
maintain and you inherit upstream fixes.

├── The decision is local to one AST node: → implement a single Rule — pick the narrowest getNodeType(), resolve types via
Scope, and report with RuleErrorBuilder; simplest to write and test.

└── You only need PHPStan to infer a better type: → write a dynamic return-type or type-specifying extension instead of a Rule — the
goal is teaching PHPStan a type, not reporting an error.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Single Rule | The violation is decidable from one AST node and its resolved types, e.g. banning a<br>method call or a risky new expression. | The check needs to know about other files, or you want to change inferred types<br>rather than report an error. |
| 2 | Collector + Rule | The verdict depends on facts spread across files, such as "this public method is<br>never referenced anywhere". | The check is fully local to one node, where a Collector adds a second class and a<br>slower two-phase pass for nothing. |
| 3 | Type extension | You do not want to report an error at all — you want PHPStan to infer a more precise<br>return type or narrow a type after a check. | You actually need to flag a violation to the developer; an extension changes<br>inference but reports nothing. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Inside processNode() you find you need to know whether something elsewhere in the<br>project references the current symbol. | Split the logic into a Collector that emits per-node data and a Rule with<br>getNodeType(CollectedDataNode::class) that reads all collected data at the end. | The Collector + Rule pair reports the cross-file violation on a fixture. |
| The rule reports an error on code that is actually fine, usually because it matched<br>on a class or method name instead of the resolved type. | Replace string name matching with Scope type resolution (isSuperTypeOf / getType)<br>and add a passing fixture to RuleTestCase that must produce no error. | RuleTestCase shows the bad case flagged and the good case clean. |
| PHPStan 2.x throws that a custom error is missing an identifier, or the error<br>cannot be ignored via ignoreErrors. | Build the error with RuleErrorBuilder and call identifier('vendor.ruleName') before<br>build() so every error carries a stable, ignorable identifier. | The analyser accepts the error and it is ignorable by that identifier. |
| A custom rule is written but PHPStan reports none of its errors, even on code that<br>should violate it. | Confirm the class is registered under services with the phpstan.rules.rule tag (or<br>in the rules: list) and that getNodeType() returns the node class actually present. | Analysing a known-bad fixture now reports the rule's error. |
| The error attaches to the top of the statement rather than the sub-expression that<br>is actually at fault, making the message confusing. | Call ->line($subNode->getLine()) on the RuleErrorBuilder using the specific child<br>node's line, instead of relying on the outer node's line. | RuleTestCase asserts the error on the expected inner line number. |
