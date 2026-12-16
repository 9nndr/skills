---
parent-skill: transactions
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/databases/transactions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A safe funds transfer with locking and deadlock retry

_Move money between two accounts. The two updates must be atomic, must not lose
concurrent updates, and must survive an InnoDB deadlock._

## GOOD

```php version=8.1
function transfer(PDO $db, int $from, int $to, int $cents): void
{
    for ($attempt = 1; ; $attempt++) {
        try {
            $db->beginTransaction();
            // consistent lock order (lowest id first) avoids deadlock cycles
            [$a, $b] = $from < $to ? [$from, $to] : [$to, $from];
            $lock = $db->prepare('SELECT balance FROM accounts WHERE id = ? FOR UPDATE');
            $lock->execute([$a]);
            $lock->execute([$b]);

            $db->prepare('UPDATE accounts SET balance = balance - ? WHERE id = ?')
               ->execute([$cents, $from]);
            $db->prepare('UPDATE accounts SET balance = balance + ? WHERE id = ?')
               ->execute([$cents, $to]);

            $db->commit();
            return;
        } catch (PDOException $e) {
            $db->rollBack();
            // 1213 deadlock, 1205 lock wait timeout — retry a few times
            if (in_array($e->errorInfo[1] ?? 0, [1213, 1205], true) && $attempt < 3) {
                usleep(50_000 * $attempt);
                continue;
            }
            throw $e;
        }
    }
}
```

## Edge Cases

### Savepoint for an optional audit row

_When: The audit insert may fail but must not abort the transfer_

```php version=8.1
$db->exec('SAVEPOINT audit');
try {
    $db->prepare('INSERT INTO audit (msg) VALUES (?)')->execute([$msg]);
} catch (PDOException $e) {
    $db->exec('ROLLBACK TO audit'); // keep the transfer, drop the audit row
}
```

## BAD

```php version=8.1
// read-modify-write with no lock and no transaction: lost updates + partial failure
$from = $db->query("SELECT balance FROM accounts WHERE id = $fromId")->fetchColumn();
$db->exec("UPDATE accounts SET balance = " . ($from - $cents) . " WHERE id = $fromId");
// if this throws, the debit already committed under autocommit
$db->exec("UPDATE accounts SET balance = balance + $cents WHERE id = $toId");
```

## WHY

The good version wraps both updates in one transaction, locks rows in a
consistent order with `FOR UPDATE`, mutates atomically (`balance - ?`), and
retries on deadlock. The wrong version reads then writes without a lock (a
concurrent transfer's update is lost), runs each statement under autocommit (a
mid-way failure leaves money debited but not credited), and interpolates input
(SQL injection).
