---
parent-skill: custom-post-types
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress Custom Post Types

## Single and archive URLs return 404

After registering a type with a rewrite slug, its single posts and archive
return 404 because the rewrite rules were never regenerated.

**Why:** WordPress caches rewrite rules; a newly registered type adds rules that only
take effect after the rule set is flushed.

**Fix:** Flush once on activation via `register_activation_hook`, or manually re-save
Settings > Permalinks; never leave `flush_rewrite_rules()` on a runtime hook.

## Custom meta never appears in the REST response

A registered meta key is missing from the `/wp/v2/{type}` response even though
the post type sets `show_in_rest`.

**Why:** Meta visibility is controlled per key: the post type opting into REST does not
automatically expose its meta; each key needs its own `show_in_rest`.

**Fix:** Pass `'show_in_rest' => true` (or a schema array) to `register_post_meta()`
for each key that should be readable and writable through REST.

## Post type key silently fails when too long or reserved

Registration fails or behaves oddly when the post type key exceeds 20
characters or collides with a reserved key such as post, page, or attachment.

**Why:** WordPress limits the post type key to 20 characters and reserves several
built-in keys, so an over-long or reserved key is rejected or shadows core.

**Fix:** Use a short, prefixed, lowercase key (for example `acme_book`) of at most 20
characters and avoid the reserved built-in names.
