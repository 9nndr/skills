---
parent-skill: sql-injection-prevention
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: SQL Injection Prevention

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What part of the query comes from user input?
├── An identifier (table, column, sort): → Resolve it through a fixed allow-list, then interpolate the matched name.
├── A variable-length IN list: → Generate one placeholder per element and bind each value.
├── Built through an ORM: → Use builder methods that bind input; if raw, pass placeholders and bindings.
└── A value (WHERE, VALUES, LIMIT): → Use a prepared statement with a bound parameter (parameterized query).
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Prepared statement with parameter binding (parameterized query) | Any user value goes into WHERE, VALUES, LIMIT, or a filter — the default and safest<br>choice for values. | The dynamic part is an identifier (table/column/sort) or SQL keyword, which cannot<br>be bound. |
| 2 | Allow-list mapping for identifiers | The dynamic part is a table name, column name, or sort direction that placeholders<br>cannot bind. | The dynamic part is a plain value — binding it is simpler and safer than an<br>allow-list. |
| 3 | ORM or query builder that binds by default | You already use Eloquent or Doctrine and the query fits the builder API, which<br>parameterizes automatically. | You must drop to a raw fragment with interpolated input — that bypasses the<br>builder's binding. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The sort column or direction comes from user input | Map the input through an allow-list of known columns and normalize direction to<br>`ASC`/`DESC`, then interpolate only the matched identifier. | An unknown sort key falls back to the default column and no raw input reaches the<br>SQL. |
| An IN clause is built from an array of user values | Generate one `?` placeholder per element and bind each value, or use the builder's<br>`whereIn()`. | The placeholder count equals the element count and no ids are concatenated |
| A LIKE search term comes from user input | Bind the term as a parameter and, for a literal substring match, escape `%` and `_`<br>with an `ESCAPE` clause before binding. | Wildcard characters in input match literally and the term is a placeholder |
| You must use whereRaw, DB::raw, or raw DQL with user input | Keep placeholders in the raw fragment and pass the values as bindings<br>(`whereRaw('col = ?', [$v])`, `setParameter()`); never interpolate the input. | The raw string has no interpolated variables, only placeholders |
| User input is passed to a stored procedure | Call the procedure with bound parameters and ensure the procedure body does not<br>concatenate those arguments into dynamic SQL. | The CALL uses placeholders and the procedure has no concatenated EXEC/PREPARE |
| A user-supplied value goes into WHERE, VALUES, or a filter | Use a prepared statement and bind the value as a parameter (parameterized query);<br>never concatenate it. | The SQL string contains only placeholders, and a `' OR 1=1 --` payload returns no<br>extra rows. |
