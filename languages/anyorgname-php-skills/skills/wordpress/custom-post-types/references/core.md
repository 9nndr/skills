---
parent-skill: custom-post-types
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress Custom Post Types

## Use capability_type with map_meta_cap for custom permissions

For per-type permissions set `capability_type` (e.g. 'book'), enable
`map_meta_cap => true`, and grant the generated capabilities to roles; keep
the default `post` capabilities only when editors should manage the type like
posts.

**Why:** Custom `capability_type` isolates who can edit the type, and `map_meta_cap`
translates meta capabilities (edit_post) to the primitive ones so per-object
checks work correctly.

## Declare post meta with register_post_meta and a sanitizer

Register each meta key with `register_post_meta()` giving `type`,
`single => true`, a `sanitize_callback`, and an `auth_callback`; add
`show_in_rest` only for keys that are safe to expose.

**Why:** Registered meta is sanitized and type-checked on save and can be surfaced in
REST, while raw `add_post_meta` on arbitrary keys is unsanitized and invisible
to the schema.

## Set show_in_rest to enable the block editor and REST

Set `'show_in_rest' => true` when the type should use the block editor
(Gutenberg) or be reachable at `/wp/v2/{rest_base}`; set an explicit
`rest_base` to control the route segment.

**Why:** The block editor and the default REST endpoints only appear when the type
opts into REST; without it the type falls back to the classic editor and has
no core REST route.

## Declare labels and supports explicitly

Provide a full `labels` array and an explicit `supports` list (title, editor,
thumbnail, custom-fields, revisions) rather than relying on defaults, and
translate every label string.

**Why:** Default labels read "Posts" everywhere and the default supports omit features
like thumbnails and revisions, so an explicit configuration yields a correct,
translatable admin experience.
