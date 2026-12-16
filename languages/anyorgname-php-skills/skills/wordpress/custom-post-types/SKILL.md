---
name: custom-post-types
description: >-
  Register WordPress custom post types with register_post_type — labels and supports, rewrite slugs,
  register_post_meta with show_in_rest, capabilities, and flushing rewrite rules on plugin
  activation. Use when the user wants custom permalinks, a rewrite slug, or an archive page for a
  content type and needs the rewrite rules to work; the user needs typed custom fields (post meta)
  on a post type, optionally readable and writable through the REST API; the user wants to model a
  new content type (books, events, products) in WordPress beyond the built-in post and page.
  Keywords: wordpress, custom-post-type, cpt, register-post-type, post-meta, show-in-rest,
  rewrite-rules, capabilities.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: wordpress
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.3'
  tags:
    - wordpress
    - custom-post-type
    - cpt
    - register-post-type
    - post-meta
    - show-in-rest
    - rewrite-rules
    - capabilities
    - custom-table
    - taxonomy
    - flush-rewrite-rules
    - performance
  requires:
    - wordpress/plugin-structure
  related:
    - wordpress/hooks-actions
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: low
    produces:
      - wp.cpt-registered
    requires:
      - wp.plugin-scaffolded
---

<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# WordPress Custom Post Types

## When to use

- The user wants custom permalinks, a rewrite slug, or an archive page for a content type and needs the rewrite rules to work.
- The user needs typed custom fields (post meta) on a post type, optionally readable and writable through the REST API.
- The user wants to model a new content type (books, events, products) in WordPress beyond the built-in post and page.

## When NOT to use

- Do not force high-volume relational records (orders, log rows, join tables) into a custom post type; use a dedicated custom table.
- Do not create a custom post type to group or classify existing content; register a custom taxonomy instead.

## Core guidance

- **Flush rewrite rules once on activation, not on every request** — Register the post type inside the activation callback and then call
`flush_rewrite_rules()` once during `register_activation_hook`; never call it
on `init` or on every page load.
- **Register the post type on the init hook** — Call `register_post_type()` from a callback hooked to `init`, not at file
load time, so WordPress core, roles, and rewrite rules are fully loaded.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
Is the data a distinct kind of content with its own records, a way to classify
existing content, or high-volume relational rows?

├── A distinct kind of editable content: → custom-post-type — register_post_type with labels, supports, rewrite, and
show_in_rest; the right model for books, events, or portfolio items edited in
the admin.

│   └── The type should use Gutenberg or REST: → show_in_rest true — required for the block editor and the default /wp/v2 route;
set an explicit rest_base and enable per-meta show_in_rest for exposed fields.

├── High-volume or relational rows: → custom-table — create a dedicated wpdb table (orders, log rows, joins); a post
type would bloat wp_posts and wp_postmeta and make queries slow.

└── A way to group or label existing content: → taxonomy — use register_taxonomy (like categories or tags) instead of a post
type; attach it to one or more post types for filtering and archives.

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Register Meta

```text
Progress:
- [ ] Call `register_post_meta('acme_book', 'isbn', [...])` with `'type' => 'string'`,
`'single' => true`, a `sanitize_callback`, and an `auth_callback`
- [ ] Add `'show_in_rest' => true` (or a schema array with type and format) to the
meta registration so the key round-trips through `/wp/v2/acme_book`
```

1. Call `register_post_meta('acme_book', 'isbn', [...])` with `'type' => 'string'`,
`'single' => true`, a `sanitize_callback`, and an `auth_callback`.
   - Verify: Saving a book stores a sanitized `isbn` value in wp_postmeta.
2. Add `'show_in_rest' => true` (or a schema array with type and format) to the
meta registration so the key round-trips through `/wp/v2/acme_book`.
   - Verify: The REST response for a book includes the `isbn` key under `meta`.

### Workflow: Register Cpt

```text
Progress:
- [ ] Add `add_action('init', 'acme_register_book_cpt')` and define the callback in
the plugin so registration runs at the right time
- [ ] Call `register_post_type('acme_book', $args)` with a full `labels` array,
explicit `supports`, `'has_archive' => true`, `'rewrite' => ['slug' => 'books']`,
and `'show_in_rest' => true`
- [ ] In `register_activation_hook(__FILE__, ...)` call the same registration
callback and then `flush_rewrite_rules()` so the new permalinks resolve
```

1. Add `add_action('init', 'acme_register_book_cpt')` and define the callback in
the plugin so registration runs at the right time.
   - Verify: The callback is invoked on init and `post_type_exists('acme_book')` returns true.
2. Call `register_post_type('acme_book', $args)` with a full `labels` array,
explicit `supports`, `'has_archive' => true`, `'rewrite' => ['slug' => 'books']`,
and `'show_in_rest' => true`.
   - Verify: The type appears in the admin menu and `/wp/v2/acme_book` responds.
3. In `register_activation_hook(__FILE__, ...)` call the same registration
callback and then `flush_rewrite_rules()` so the new permalinks resolve.
   - Verify: A freshly created book's single URL loads instead of returning 404.

## Best practices

- For per-type permissions set `capability_type` (e.g
- Register each meta key with `register_post_meta()` giving `type`,
`single => true`, a `sanitize_callback`, and an `auth_callback`; add
`show_in_rest` only for keys that are safe to expose
- Set `'show_in_rest' => true` when the type should use the block editor
(Gutenberg) or be reachable at `/wp/v2/{rest_base}`; set an explicit
`rest_base` to control the route segment
- Provide a full `labels` array and an explicit `supports` list (title, editor,
thumbnail, custom-fields, revisions) rather than relying on defaults, and
translate every label string

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Calling flush_rewrite_rules on every init | Flushing rebuilds the entire rewrite rule set and hits the database on each page load, causing a measurable performance regression sitewide. | Register the type on `init`, but flush only inside the activation callback (register_activation_hook) so it runs once. |
| Registering meta without a sanitize or auth callback | Unsanitized meta stores raw user input and, when exposed to REST, lets any authorized-to-edit user write arbitrary values, opening XSS and privilege issues. | Provide a `sanitize_callback` matching the declared `type` and an `auth_callback` that checks the editing capability for the object. |
| Using a generic, unprefixed post type key | Unprefixed keys collide with other plugins and themes that register the same name, silently overriding each other and corrupting queries. | Prefix the key with a short vendor slug (for example `acme_event`) to keep it unique across the site. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Single and archive URLs return 404** — WordPress caches rewrite rules; a newly registered type adds rules that only
take effect after the rule set is flushed. Fix: Flush once on activation via `register_activation_hook`, or manually re-save
Settings > Permalinks; never leave `flush_rewrite_rules()` on a runtime hook.
2. **Custom meta never appears in the REST response** — Meta visibility is controlled per key: the post type opting into REST does not
automatically expose its meta; each key needs its own `show_in_rest`. Fix: Pass `'show_in_rest' => true` (or a schema array) to `register_post_meta()`
for each key that should be readable and writable through REST.
3. **Post type key silently fails when too long or reserved** — WordPress limits the post type key to 20 characters and reserves several
built-in keys, so an over-long or reserved key is rejected or shadows core. Fix: Use a short, prefixed, lowercase key (for example `acme_book`) of at most 20
characters and avoid the reserved built-in names.

## Performance notes

- **Flush rewrite rules once on activation, not on every request** — Register the post type inside the activation callback and then call
`flush_rewrite_rules()` once during `register_activation_hook`; never call it
on `init` or on every page load.

## Production checklist

- [ ] flush_rewrite_rules runs inside the activation hook and nowhere on runtime hooks.
- [ ] A full translated labels array and an explicit supports list are provided.
- [ ] Each register_post_meta call sets type, sanitize_callback, and auth_callback.
- [ ] The post type key is vendor-prefixed, lowercase, and at most 20 characters.
- [ ] register_post_type runs from an init-hooked callback, not at file load.
- [ ] show_in_rest is set intentionally on the type and only on meta keys safe to expose.

## Version notes

- **register_post_meta available since WordPress 4.6** (PHP >=7.4) — `register_post_meta()` with per-key `show_in_rest` has been available since
WordPress 4.6 (the object-subtype form since 4.9.8); before it, meta had to be
registered with the lower-level register_meta.
- **show_in_rest and the block editor require WordPress 4.6+/5.0+** (PHP >=7.4) — The `show_in_rest` argument has been available since WordPress 4.6 and is what
makes a post type editable in the block editor introduced in WordPress 5.0;
older cores fall back to the classic editor.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/wordpress/custom-post-types.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [wordpress/plugin-structure](../../wordpress/plugin-structure/SKILL.md)  
**Related:** [wordpress/hooks-actions](../../wordpress/hooks-actions/SKILL.md)  

<!-- graph-fragment: graph/fragments/wordpress/custom-post-types.yaml -->

## Skill contract

**Produces:** `wp.cpt-registered`  
**Requires:** `wp.plugin-scaffolded`  
**Risk:** low · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/wordpress/custom-post-types.yaml -->
