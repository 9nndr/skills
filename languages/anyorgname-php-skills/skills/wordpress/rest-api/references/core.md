---
parent-skill: rest-api
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress REST API

## Define an args schema with sanitize and validate callbacks

Declare each parameter in the `args` array with `required`, `type`,
`sanitize_callback`, and `validate_callback` so input is cleaned and rejected
before the handler runs.

**Why:** The args schema centralizes input handling: sanitize normalizes the value and
validate returns a WP_Error for bad input, keeping the callback free of manual
checks.

## Structure non-trivial routes as a controller

For anything beyond a single route, extend `WP_REST_Controller` (or a class
like it) with register_routes, permission methods, get_item_schema, and
handlers, instead of many loose closures.

**Why:** A controller groups the routes, schema, and permission logic for a resource,
giving consistent responses and a discoverable schema that clients and the
block editor can use.

## Authenticate same-origin requests with cookie plus X-WP-Nonce

For logged-in, same-origin (theme or admin) requests send the `wp_rest` nonce
in the `X-WP-Nonce` header alongside the auth cookie; use application passwords
for external, machine-to-machine clients.

**Why:** Cookie authentication only trusts the request when the nonce proves it came
from your own pages, while application passwords give external clients a
revocable credential over HTTPS.

## Return WP_REST_Response and WP_Error with proper status

Return a `WP_REST_Response` (or a value REST will wrap) on success and a
`WP_Error` with an HTTP status in its data on failure, rather than echoing or
using wp_send_json.

**Why:** WP_Error carries a machine code, message, and status that REST renders as a
correct JSON error, while echoing bypasses the REST response pipeline and
corrupts the body.
