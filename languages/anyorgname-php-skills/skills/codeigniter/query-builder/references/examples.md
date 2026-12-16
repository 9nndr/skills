---
parent-skill: query-builder
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/query-builder/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Filter by untrusted input with bound values

_A CodeIgniter 4 query filters users by a role supplied in the request._

## GOOD

```php version=8.1
$role = $this->request->getGet('role');
$rows = $db->table('users')
    ->select('id, email, role')
    ->where('role', $role)   // value is bound and escaped
    ->limit(50)
    ->get()
    ->getResultArray();
```

## Edge Cases

### Dynamic sort column

_When: The sort column comes from input_

```php version=8.1
$allowed = ['email', 'created_at'];
$sort = in_array($input, $allowed, true) ? $input : 'email';
$builder->orderBy($sort, 'ASC');
```

## BAD

```php version=8.1
$role = $this->request->getGet('role');
// input interpolated into the SQL string — SQL injection
$rows = $db->query("SELECT * FROM users WHERE role = '$role'")->getResultArray();
```

## WHY

The good version passes the value to `where()`, so the driver binds and escapes it,
and projects only needed columns with a limit. The wrong version interpolates input
into raw SQL, which lets `' OR '1'='1` dump the table.
