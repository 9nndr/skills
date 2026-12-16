---
parent-skill: eloquent-relationships
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Eloquent Relationships

## Counting related rows in PHP loads the whole relation

Calling `count($post->comments)` or `$post->comments->count()` hydrates every
related row just to get a number.

**Why:** Loading the full relation to count wastes memory and a query when the database
can return the count directly.

**Fix:** Use `withCount('comments')` on the parent query and read `$post->comments_count`,
or `$post->comments()->count()` for a single aggregate query.

## N+1 queries from lazy loading in a loop

Accessing `$post->author` inside a `foreach ($posts as $post)` loop issues one
extra query per post — the classic N+1 problem.

**Why:** Each lazy access is a separate query, so a page listing 100 posts runs 101
queries and scales linearly with row count.

**Fix:** Eager load up front — `Post::with('author')->get()` — or `$posts->load('author')`
on an already-loaded collection, collapsing it to two queries.

## Confusing the relationship property with the method

`$user->posts` returns a loaded Collection while `$user->posts()` returns a
query builder; calling collection methods on the query (or vice versa) fails.

**Why:** Dynamic property access executes and caches the relation, but the method form
returns an unexecuted builder for further constraints.

**Fix:** Use the method form (`$user->posts()->where(...)`) to add constraints and the
property form (`$user->posts`) to read the already-loaded results.

## Non-conventional foreign keys silently break relations

When the foreign key does not follow the `<parent>_id` convention, Eloquent
guesses the wrong column and the relation resolves to null or empty.

**Why:** Eloquent infers key names by convention; a column like `author_uuid` is not
detected, so the relation quietly returns nothing.

**Fix:** Pass the keys explicitly — `belongsTo(User::class, 'author_uuid', 'uuid')` — so
Eloquent joins on the real columns.
