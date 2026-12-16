---
parent-skill: sql-injection-prevention
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/security/sql-injection-prevention/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: SQL Injection Prevention

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Leaving PDO emulated prepares on with untrusted queries | Emulated prepares still parameterize correctly, but they weaken the value/query<br>separation, allow multi-statement payloads on some drivers, and mask driver-level<br>type errors. | Set `PDO::ATTR_EMULATE_PREPARES => false` (and `PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION`)<br>so the server does the parameter binding. |
| Relying on manual escaping or addslashes | Escaping is fragile against charset tricks, numeric and identifier contexts, and<br>missed call sites; one forgotten escape re-opens the hole. | Prefer parameterized prepared statements everywhere; reserve escaping only for the<br>rare identifier case that an allow-list cannot cover. |
| Concatenating input into the SQL string | The input becomes part of the executable SQL, so a crafted value like<br>`' OR '1'='1` rewrites the query — this is the canonical injection. | Use a prepared statement with a bound parameter:<br>`$stmt = $pdo->prepare('SELECT * FROM users WHERE email = ?'); $stmt->execute([$email]);`. |
