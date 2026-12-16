---
parent-skill: cycle-orm
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A bound repository finder with eager loading

_A Spiral Cycle repository finds users by an input email and eager-loads their posts._

## GOOD

```php version=8.1
final class UserRepository extends Repository
{
    public function findWithPosts(string $email): ?User
    {
        return $this->select()
            ->where('email', $email)   // value is bound
            ->load('posts')            // eager-load avoids N+1
            ->fetchOne();
    }
}
```

## Edge Cases

### Persisting a change

_When: The caller updates the entity_

```php version=8.1
$user->deactivate();
$em->persist($user);
$em->run();
```

## BAD

```php version=8.1
// Input concatenated into SQL (injection) and lazy posts access will N+1
$user = $this->select()->where("email = '$email'")->fetchOne();
foreach ($someUsers as $u) { $u->getPosts(); } // one query per user
```

## WHY

The good version binds the email argument, eager-loads posts in one extra query, and
persists atomically. The wrong version concatenates input into SQL and lazily loads
posts inside a loop, causing both an injection hole and N+1 queries.
