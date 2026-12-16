---
parent-skill: sql-injection-prevention
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Parameterized query versus string concatenation

_A login/lookup query filters users by an email that arrives from request input._

## GOOD

```php version=8.2
$pdo = new PDO($dsn, $user, $pass, [
    PDO::ATTR_EMULATE_PREPARES => false,
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);
$stmt = $pdo->prepare('SELECT id, name FROM users WHERE email = :email');
$stmt->execute([':email' => $_POST['email']]);
$user = $stmt->fetch(PDO::FETCH_ASSOC);
// The email is bound as data; `' OR '1'='1` matches no row.
```

## Edge Cases

### Dynamic ORDER BY cannot be bound — use an allow-list

_When: The sort column comes from input and placeholders cannot bind identifiers_

```php version=8.2
$columns = ['name' => 'name', 'date' => 'created_at'];
$column = $columns[$_GET['sort'] ?? 'name'] ?? 'name';
$dir = strtoupper($_GET['dir'] ?? '') === 'DESC' ? 'DESC' : 'ASC';
$sql = "SELECT id, name FROM users ORDER BY {$column} {$dir}";
$rows = $pdo->query($sql)->fetchAll();
```

### Variable-length IN list needs one placeholder per element

_When: Filtering by an array of ids from input_

```php version=8.2
$ids = array_map('intval', (array) $_GET['ids']);
$ph = implode(',', array_fill(0, count($ids), '?'));
$stmt = $pdo->prepare("SELECT * FROM orders WHERE id IN ($ph)");
$stmt->execute($ids);
```

### PHP 7.4 mysqli equivalent

_When: The project runs on PHP 7.4 and uses mysqli_

```php version=7.4
$stmt = $mysqli->prepare('SELECT id, name FROM users WHERE email = ?');
$stmt->bind_param('s', $_POST['email']);
$stmt->execute();
$result = $stmt->get_result();
```

## BAD

```php version=8.2
// Concatenating input into the SQL — classic SQL injection.
$email = $_POST['email'];
$sql = "SELECT id, name FROM users WHERE email = '" . $email . "'";
$user = $pdo->query($sql)->fetch(PDO::FETCH_ASSOC);
// Input `' OR '1'='1` returns every user.
```

## WHY

The good version sends the SQL and the data on separate channels, so the database
parses the query once and treats the email strictly as a value — the injection
payload cannot change the query. The wrong version splices attacker-controlled text
into the SQL, so `' OR '1'='1` rewrites the WHERE clause and leaks every row.
Identifiers (ORDER BY) and IN lists cannot be bound, so they need an allow-list and
per-element placeholders respectively.
