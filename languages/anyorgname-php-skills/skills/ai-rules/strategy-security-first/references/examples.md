---
parent-skill: strategy-security-first
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-security-first/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Bind untrusted input instead of concatenating it

_A search endpoint takes a term from the request and looks up matching users. The
term is fully external and must be treated as hostile._

## GOOD

```php version=8.2
// Untrusted term is bound as a parameter; it can never change the statement.
$term = (string) ($request->query('q') ?? '');
$stmt = $pdo->prepare('SELECT id, name FROM users WHERE name LIKE :term');
$stmt->execute(['term' => '%' . $term . '%']);
$rows = $stmt->fetchAll();
```

## BAD

```php version=8.2
// Untrusted term is concatenated straight into the SQL, and the raw term is
// logged — an injection hole plus a data leak in one.
$term = $_GET['q'];
error_log("search: $term");
$rows = $pdo->query("SELECT id, name FROM users WHERE name LIKE '%$term%'")
    ->fetchAll();
```

## WHY

The secure version binds the external term as a parameter, so the database treats
it strictly as data and the statement's meaning is fixed. The wrong version
concatenates the term into the query, letting a crafted value rewrite the SQL, and
logs the raw term, widening the exposure. Same feature, opposite safety posture.
