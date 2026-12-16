---
parent-skill: routing
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Symfony Routing

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
How should this endpoint be exposed and matched?
├── Path captures an id or slug that feeds a lookup: → parameterized route — add a placeholder plus a requirements constraint
├── Several actions share a base path or need versioning: → prefixed group — a class-level prefix or a versioned routes.yaml import
└── One fixed path, no captured segments: → attribute route — a single
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Attribute route on the action | Application controllers you own; the path belongs next to the handler. | Importing third-party bundle routes or applying a global prefix across a namespace. |
| 2 | routes.yaml import with a prefix | Applying a version or base prefix to a whole controller directory or a bundle. | A single controller only needs a local path — an attribute is simpler. |
| 3 | Hand-written YAML route entry | Routing to a controller you cannot annotate, or wiring special routes like redirects. | You control the controller and could place a #[Route] attribute on it instead. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A controller or template needs a URL that points at an existing route. | Call `generateUrl('route_name', params)` (or `path()` in Twig) with all required<br>placeholders, never a literal path. | The generated URL round-trips back to the same route under `router:match`. |
| An action should answer only specific verbs, such as GET for reads or POST for writes. | Set `methods: ['GET']` (or the exact verbs) on the `#[Route]`. | A request with an unsupported verb returns HTTP 405 Method Not Allowed. |
| The path carries an id or slug that will feed a database lookup. | Add a placeholder with a `requirements` regex (e.g. `['id' => '\d+']`) and restrict<br>the route with `methods:`. | `router:match /users/5` matches while `/users/abc` returns no match. |
| Many actions in one controller share a base path and name segment. | Add a class-level `#[Route('/api/users', name: 'api_users_')]` prefix and keep each<br>action path relative. | `debug:router` lists every action under the shared prefix with the name prefix applied. |
| A public API must expose multiple versions of the same resources. | Import each version's controllers under a `prefix: /api/vN` and `name_prefix:<br>api_vN_` in `routes.yaml`. | `/api/v1/...` and `/api/v2/...` resolve to independent controller sets. |
