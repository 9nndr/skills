---
parent-skill: rest-api
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress REST API

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reading input from superglobals instead of the request | Superglobals bypass the args schema, so values arrive unsanitized and unvalidated, and the route's self-documented schema no longer matches its behavior. | Declare parameters in the args array and read them with `$request->get_param('x')` so sanitize and validate callbacks apply. |
| permission_callback set to __return_true on a write route | __return_true grants access to every anonymous caller, turning the route into an unauthenticated write or data-leak endpoint. | Replace it with a real check such as `current_user_can('edit_posts')` or an ownership test, reserving __return_true for genuinely public reads. |
| Registering routes under an unversioned or generic namespace | Generic namespaces collide with other plugins and leave no room to evolve the API, forcing breaking changes on existing clients. | Use a vendor-versioned namespace such as `acme/v1` and bump to `acme/v2` for incompatible changes. |
