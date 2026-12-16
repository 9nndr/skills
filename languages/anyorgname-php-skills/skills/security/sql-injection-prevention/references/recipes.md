---
parent-skill: sql-injection-prevention
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: SQL Injection Prevention

## Recipe: Safe Dynamic Order By

1. Declare a fixed map of accepted sort keys to real column names, e.g.
`['name' => 'name', 'date' => 'created_at']`.
   - Verify: Only keys present in the map can ever reach the SQL
2. Look up the requested sort key in the map and fall back to a safe default when it
is missing; normalize direction to exactly `ASC` or `DESC`.
   - Verify: An unknown sort key yields the default column, never raw input
3. Build the query with the resolved column and direction interpolated, and keep all
filter values as bound placeholders.
   - Verify: The final SQL contains only allow-listed identifiers plus placeholders

## Recipe: Parameterize With Pdo

1. Create the PDO instance with `ATTR_EMULATE_PREPARES => false` and
`ATTR_ERRMODE => ERRMODE_EXCEPTION`.
   - Verify: A failing query throws a PDOException and prepares run server-side
2. Write the SQL with named placeholders (`WHERE email = :email`) and call
`$pdo->prepare($sql)`.
   - Verify: The SQL string contains no interpolated input, only placeholders
3. Pass the user values as an associative array to `$stmt->execute([':email' => $email])`
and read results from the statement.
   - Verify: A payload like `' OR 1=1 --` returns zero rows instead of the whole table
