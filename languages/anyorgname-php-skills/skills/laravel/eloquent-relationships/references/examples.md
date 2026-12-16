---
parent-skill: eloquent-relationships
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Eager load a relationship to avoid N+1

_A blog index lists posts and each post's author; reading the author lazily in
the loop causes one query per post (N+1)._

## GOOD

```php version=8.x
// Two queries total: one for posts, one whereIn for authors.
$posts = Post::with('author')->latest()->get();

foreach ($posts as $post) {
    echo $post->author->name; // already loaded, no query
}
```

## Edge Cases

### Already-loaded collection

_When: The posts are already in memory and you cannot rebuild the query_

```php version=8.x
$posts->loadMissing('author'); // load only if not already present
```

### Nested and constrained eager load

_When: You need the author's team and only published posts, minimal columns_

```php version=8.x
$posts = Post::with([
    'author:id,name,team_id',
    'author.team:id,name',
])->where('published', true)->get();
```

## BAD

```php version=8.x
// N+1: one extra query per post for $post->author.
$posts = Post::latest()->get();

foreach ($posts as $post) {
    echo $post->author->name; // fires a query every iteration
}
```

## WHY

Lazy access runs one query per row, so 100 posts trigger 101 queries. `with('author')`
batches the authors into a single `whereIn` query, giving a constant two queries.
`loadMissing()` covers the case where the collection is already hydrated, and dot-path
plus column selects keep nested eager loads lean.
