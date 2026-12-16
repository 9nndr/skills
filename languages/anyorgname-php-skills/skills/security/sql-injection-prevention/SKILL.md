---
name: sql-injection-prevention
description: >-
  Prevent SQL injection in PHP with prepared statements and parameter binding (PDO, mysqli), safe
  ORM/query-builder use, allow-listed identifiers, and least-privilege database access. Use when the
  user reviews or fixes code for a SQL injection vulnerability, including dynamic ORDER BY, LIKE, or
  IN clauses; the user wants to replace string-concatenated SQL with prepared statements and bound
  parameters in PDO or mysqli; the user builds a SQL query that includes request, form, or API input
  and must stop SQL injection. Keywords: sql, injection, input, security, pdo, mysqli,
  prepared-statements, orm-safety.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: security
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.4'
  tags:
    - sql
    - injection
    - input
    - security
    - pdo
    - mysqli
    - prepared-statements
    - orm-safety
    - nosql
    - static
    - emulated-prepares
    - escaping
  related:
    - ai-rules/strategy-security-first
    - audit/project-analysis
    - audit/security
    - codeigniter/query-builder
    - laravel/eloquent-relationships
    - security/owasp-top-10-php
    - spiral/cycle-orm
    - testing/pest-basics
    - testing/security-testing
  behavior:
    - ai-rules/strategy-no-untested-refactor
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.95
    risk: high
    produces:
      - security.sql-safe
    requires:
      - db.queries-present
---

<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# SQL Injection Prevention

## When to use

- The user reviews or fixes code for a SQL injection vulnerability, including dynamic ORDER BY, LIKE, or IN clauses.
- The user wants to replace string-concatenated SQL with prepared statements and bound parameters in PDO or mysqli.
- The user builds a SQL query that includes request, form, or API input and must stop SQL injection.

## When NOT to use

- Do not use this skill when there is no SQL database — pure NoSQL, key-value,
or in-memory stores have different injection models (e.g. NoSQL operator injection).
- Do not apply this skill to a fully static query with no variable input; a fixed
string literal with no interpolation cannot be injected.

## Core guidance

- **Allow-list identifiers because they cannot be bound** — When a table name, column name, sort column, or sort direction is dynamic, map
the user value through a fixed allow-list of known-safe identifiers instead of
binding it — placeholders bind values, not identifiers.
- **Keep ORM and query-builder input in bindings, not raw fragments** — In Eloquent or Doctrine, pass user input through builder methods that bind it
(`where('col', $value)`, Doctrine `setParameter()`); when a raw fragment is
unavoidable (`whereRaw`, DQL), still use placeholders and bind the values.
- **Bind values with prepared statements, never concatenate** — Send every user-supplied value as a bound parameter (`?` or `:name`) through a
prepared statement, and never interpolate or concatenate that value into the SQL
string.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
What part of the query comes from user input?
├── An identifier (table, column, sort): → Resolve it through a fixed allow-list, then interpolate the matched name.
├── A variable-length IN list: → Generate one placeholder per element and bind each value.
├── Built through an ORM: → Use builder methods that bind input; if raw, pass placeholders and bindings.
└── A value (WHERE, VALUES, LIMIT): → Use a prepared statement with a bound parameter (parameterized query).
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Safe Dynamic Order By

```text
Progress:
- [ ] Declare a fixed map of accepted sort keys to real column names, e.g
- [ ] Look up the requested sort key in the map and fall back to a safe default when it
is missing; normalize direction to exactly `ASC` or `DESC`
- [ ] Build the query with the resolved column and direction interpolated, and keep all
filter values as bound placeholders
```

1. Declare a fixed map of accepted sort keys to real column names, e.g.
`['name' => 'name', 'date' => 'created_at']`.
   - Verify: Only keys present in the map can ever reach the SQL
2. Look up the requested sort key in the map and fall back to a safe default when it
is missing; normalize direction to exactly `ASC` or `DESC`.
   - Verify: An unknown sort key yields the default column, never raw input
3. Build the query with the resolved column and direction interpolated, and keep all
filter values as bound placeholders.
   - Verify: The final SQL contains only allow-listed identifiers plus placeholders

### Workflow: Parameterize With Pdo

```text
Progress:
- [ ] Create the PDO instance with `ATTR_EMULATE_PREPARES => false` and
`ATTR_ERRMODE => ERRMODE_EXCEPTION`
- [ ] Write the SQL with named placeholders (`WHERE email = :email`) and call
`$pdo->prepare($sql)`
- [ ] Pass the user values as an associative array to `$stmt->execute([':email' => $email])`
and read results from the statement
```

1. Create the PDO instance with `ATTR_EMULATE_PREPARES => false` and
`ATTR_ERRMODE => ERRMODE_EXCEPTION`.
   - Verify: A failing query throws a PDOException and prepares run server-side
2. Write the SQL with named placeholders (`WHERE email = :email`) and call
`$pdo->prepare($sql)`.
   - Verify: The SQL string contains no interpolated input, only placeholders
3. Pass the user values as an associative array to `$stmt->execute([':email' => $email])`
and read results from the statement.
   - Verify: A payload like `' OR 1=1 --` returns zero rows instead of the whole table

## Best practices

- For an `IN (...)` clause built from an array, generate one placeholder per element
(e.g
- Connect the application with a database account that has only the privileges it
needs (typically `SELECT`, `INSERT`, `UPDATE`, `DELETE` on its own schema) and no
`DROP`, `GRANT`, or file privileges
- Pass a LIKE search term as a bound parameter and, when the input must be a literal
substring, escape the `%` and `_` wildcards (with an `ESCAPE` clause) before
binding

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Leaving PDO emulated prepares on with untrusted queries | Emulated prepares still parameterize correctly, but they weaken the value/query<br>separation, allow multi-statement payloads on some drivers, and mask driver-level<br>type errors. | Set `PDO::ATTR_EMULATE_PREPARES => false` (and `PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION`)<br>so the server does the parameter binding. |
| Relying on manual escaping or addslashes | Escaping is fragile against charset tricks, numeric and identifier contexts, and<br>missed call sites; one forgotten escape re-opens the hole. | Prefer parameterized prepared statements everywhere; reserve escaping only for the<br>rare identifier case that an allow-list cannot cover. |
| Concatenating input into the SQL string | The input becomes part of the executable SQL, so a crafted value like<br>`' OR '1'='1` rewrites the query — this is the canonical injection. | Use a prepared statement with a bound parameter:<br>`$stmt = $pdo->prepare('SELECT * FROM users WHERE email = ?'); $stmt->execute([$email]);`. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Trying to bind a table or column name** — Placeholders are for values only; developers assume they cover identifiers and then
fall back to interpolation, re-introducing injection. Fix: Resolve the identifier through an allow-list array and interpolate only the
matched, known-safe name.
2. **Passing an array to a single IN placeholder** — Developers expect the driver to expand arrays; it does not, and a common
workaround is to `implode()` the raw ids, which is injectable. Fix: Build `count($ids)` placeholders dynamically and bind each id, or use a
query-builder `whereIn()` that generates the placeholders for you.
3. **Interpolating input into whereRaw or DQL** — Teams assume the ORM sanitizes everything, so raw-expression injections slip
through code review as "we use Eloquent/Doctrine, we are safe". Fix: Pass bindings to the raw method (`whereRaw('name = ?', [$name])`) or use
`setParameter()` in DQL so the value is bound, not interpolated.

## Production checklist

- [ ] Every dynamic table name, column name, and sort direction is validated against a
fixed allow-list, never interpolated straight from input.
- [ ] Each query path has a test feeding a hostile payload (e.g. `' OR 1=1 --`) and
asserting the query returns no extra rows and does not error.
- [ ] The application database account is limited to the CRUD privileges it needs and has
no schema-altering or file privileges.
- [ ] Every query that touches request, form, header, cookie, or third-party input uses
bound parameters — grep the codebase for string concatenation into SQL.
- [ ] PDO is created with `ATTR_EMULATE_PREPARES => false` and
`ATTR_ERRMODE => ERRMODE_EXCEPTION` so parameters bind server-side and failures
surface loudly.

## Version notes

- **Legacy mysql_* API removed in PHP 7** (PHP >=7.4) — The old `mysql_*` functions were removed in PHP 7; use PDO or mysqli with prepared
statements, which have been available since PHP 5.1 (PDO) and 5.0 (mysqli).
- **PDO emulated prepares default persists across 7.4 to 8.4** (PHP >=7.4) — From PHP 7.4 through 8.4, `PDO::ATTR_EMULATE_PREPARES` still defaults to true, so
explicitly disable it for server-side binding on every connection.

## Security

- **Layer least privilege and error hiding behind binding** — Behind parameter binding, add defense in depth — a least-privilege DB user, hidden
raw SQL error messages in production, and input validation on shape and length.
- **Treat every external value as hostile SQL input** — Treat all request, header, cookie, file, and third-party API data as untrusted and
route it into queries only as bound parameters — assume an attacker fully controls
every byte.
- **Stored procedures are safe only when they parameterize** — Call stored procedures with bound parameters, and inside the procedure avoid
dynamic SQL built by concatenation; if dynamic SQL is required, bind through the
driver's prepared-statement mechanism.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/security/sql-injection-prevention.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/security.md](references/security.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [ai-rules/strategy-security-first](../../ai-rules/strategy-security-first/SKILL.md), [audit/project-analysis](../../audit/project-analysis/SKILL.md), [audit/security](../../audit/security/SKILL.md), [codeigniter/query-builder](../../codeigniter/query-builder/SKILL.md), [laravel/eloquent-relationships](../../laravel/eloquent-relationships/SKILL.md), [security/owasp-top-10-php](../../security/owasp-top-10-php/SKILL.md), [spiral/cycle-orm](../../spiral/cycle-orm/SKILL.md), [testing/pest-basics](../../testing/pest-basics/SKILL.md), [testing/security-testing](../../testing/security-testing/SKILL.md)  
**Behavior constraints:** [ai-rules/strategy-no-untested-refactor](../../ai-rules/strategy-no-untested-refactor/SKILL.md)  

<!-- graph-fragment: graph/fragments/security/sql-injection-prevention.yaml -->

## Skill contract

**Produces:** `security.sql-safe`  
**Requires:** `db.queries-present`  
**Risk:** high · **Confidence:** 0.95

<!-- contract-fragment: contracts/fragments/security/sql-injection-prevention.yaml -->
