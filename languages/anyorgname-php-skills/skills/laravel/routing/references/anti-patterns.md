---
parent-skill: routing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laravel Routing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Business logic inside route closures | Fat closures block route caching, cannot be unit-tested in isolation, and turn the route file into an unreadable god-file. | Move the logic into a controller or invokable action and reference it from the route so it caches and is testable. |
| Hardcoding URL paths in views and redirects | Hardcoded paths break silently on any URL change and scatter the URL scheme across the codebase. | Name every route and build URLs with `route('users.edit', $user)` so a path change is a single edit. |
| Manually fetching models from raw route params | Manual lookups duplicate the not-found handling, skip binding-level scoping, and<br>treat the raw id as trusted input across many actions. | Type-hint the model in the action signature so binding resolves it, returns 404<br>on miss, and applies any scoped or custom-key binding rules. |
