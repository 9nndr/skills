---
parent-skill: eloquent-relationships
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-relationships/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Eloquent Relationships

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
How many rows relate, and does one model own many types of parent?

├── Many-to-many: → belongsToMany on both models over a pivot table, using attach/detach/sync to
manage links and withPivot for extra columns.

├── One-to-many: → hasMany on the parent and belongsTo on the child (user hasMany posts; post
belongsTo user).

├── One-to-one: → hasOne on the parent, belongsTo on the child that owns the foreign key (user
hasOne profile; profile belongsTo user).

└── Polymorphic: → morphMany on each parent and morphTo on the child (post morphMany comments,
video morphMany comments, comment morphTo commentable).

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | with() on the query builder<br> | You start from a query and know up front which relations the view needs;<br>this is the default fix for N+1. | The models are already loaded — use load()/loadMissing() instead of re-querying. |
| 2 | loadMissing() on a loaded model or collection<br> | You already hold hydrated models and are unsure whether the relation was<br>eager loaded earlier in the request. | You are still building the query — with() is cleaner and avoids a second round trip. |
| 3 | withCount() / withSum()<br> | You only need the number or sum of related rows, not the rows themselves —<br>a post's comment count for a listing. | You actually render the related rows; then eager load them with with(). |
| 4 | Query-builder join()<br> | You run a heavy reporting aggregate over millions of rows where hydrating<br>models would exhaust memory. | You need model instances, casts, accessors, or relationship convenience —<br>a join returns raw rows only. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Creating a related model via `->create($request->all())` throws MassAssignmentException<br>or silently saves attacker-controlled columns. | Set an explicit `$fillable` allow-list on the related model and pass only validated,<br>named attributes to relationship create/save methods. | Unlisted attributes are ignored and only whitelisted columns persist. |
| A relationship is accessed inside a loop and query count grows with row count (N+1). | Eager load with `Model::with('relation')` on the query, or `load('relation')` on<br>an already-loaded collection. | The debug bar or `DB::listen` shows a constant query count regardless of row count. |
| A relation two levels deep (post.comments.author) still issues per-row queries. | Eager load the nested path with dot syntax — `with('comments.author')` — not just<br>the first level. | Accessing the nested relation adds no queries under preventLazyLoading. |
| A belongsTo relation resolves to null even though a parent exists. | Check the foreign-key and owner-key names; pass them explicitly to belongsTo when<br>they do not follow the `parent_id` convention. | `$child->parent` returns the expected model after fixing the key arguments. |
| Extra pivot columns are not accessible via `$model->pivot`. | Declare them with `->withPivot('role', 'expires_at')` and `->withTimestamps()`<br>on the belongsToMany definition. | `$user->roles->first()->pivot->role` returns the pivot value. |
