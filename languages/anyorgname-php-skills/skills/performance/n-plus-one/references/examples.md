---
parent-skill: n-plus-one
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/performance/n-plus-one/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Collapse an N+1 with constrained eager loading

_A blog index lists posts with each post's author name and its comment count. A
naive version fires one query per post for the author and one per post for the count._

## GOOD

```php version=8.1
// 3 queries total regardless of post count: posts, authors batch, comment counts
$posts = Post::query()
    ->with('author:id,name')     // one WHERE id IN (...) for all authors
    ->withCount('comments')      // single aggregate, no per-row COUNT
    ->latest()
    ->paginate(20);              // bound N so a request cannot explode query size

foreach ($posts as $post) {
    echo $post->author->name;    // resolved from the eager-loaded batch
    echo $post->comments_count;  // attribute from withCount, no query
}
```

## Edge Cases

### Nested relation the view also reads

_When: The template also shows the author's team name_

```php version=8.1
Post::with('author.team:id,name')->paginate(20); // eager load the whole path
```

### Doctrine equivalent with a fetch join

_When: The ORM is Doctrine, not Eloquent_

```php version=7.4
$qb->select('p', 'a')
   ->from(Post::class, 'p')
   ->leftJoin('p.author', 'a'); // fetch join loads authors with posts
```

## BAD

```php version=8.1
$posts = Post::latest()->paginate(20);
foreach ($posts as $post) {
    echo $post->author->name;          // lazy: 1 query per post (N)
    echo $post->comments()->count();   // 1 COUNT query per post (another N)
}
```

## WHY

The good version eager loads the author in a single batched query, gets counts
via `withCount` in one aggregate, and paginates so N is bounded — total queries
stay constant. The wrong version lazy loads the author (N queries) and counts
comments per row (another N queries), so the query count grows with the page and
the DB load scales with data, a latency and DoS risk.
