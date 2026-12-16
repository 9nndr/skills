---
parent-skill: active-record
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Yii2 Active Record

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Concatenating input into the where condition | String interpolation puts untrusted data into the SQL, opening a direct SQL injection vulnerability. | Use the hash condition `['name' => $name]` or a named placeholder with a bound parameter. |
| Skipping validation with save(false) | Bypassing validation lets malformed or hostile data reach the database, defeating the model rules. | Only use `save(false)` for trusted internal writes; validate untrusted input by letting `save()` run the rules. |
| Querying relations inside the render loop | Per-row relation access reintroduces the N+1 query storm that eager loading exists to prevent. | Eager-load every relation the view touches with `->with(...)` before the loop. |
