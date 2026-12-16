---
parent-skill: custom-post-types
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: WordPress Custom Post Types

> Walk this engine before choosing an implementation path.

## Decision Tree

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

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Custom post type | The data is a distinct kind of editable content that benefits from the admin<br>UI, permalinks, revisions, and the block editor. | The data is purely a classification of other content, or it is high-volume<br>relational data that would bloat wp_posts. |
| 2 | Taxonomy | You need to group, filter, or label existing content across one or more post<br>types (genres, regions, topics). | The items are standalone records that users create and edit directly rather<br>than terms applied to other content. |
| 3 | Custom database table | The data is high-volume, relational, or queried on many columns (orders,<br>analytics, mappings) where meta queries would not scale. | The volume is modest and you want the admin UI, permalinks, and REST for free. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Single posts or the archive of a newly registered type return 404 even though<br>the type is registered and posts exist. | Flush rewrite rules once — re-save Settings > Permalinks or run the activation<br>flush — and confirm the rewrite slug is set. | The single and archive URLs load with HTTP 200 after flushing. |
| A custom capability_type was set but users with the expected role get<br>permission-denied when creating or editing the type. | Grant the generated capabilities to the role and enable<br>`'map_meta_cap' => true` so meta capabilities resolve to the primitives. | The target role can add and edit the type without a capability error. |
| The registered type never shows in the admin menu or cannot be queried on the<br>front end. | Set `'public' => true` (or `show_ui` and `show_in_menu` explicitly) and confirm<br>registration happens on init. | The type appears under the admin menu and WP_Query returns its posts. |
| A custom field either does not persist on save or is missing from the REST<br>response for the post. | Register the key with register_post_meta including type, single, a<br>sanitize_callback, and show_in_rest for the REST case. | Saving stores the value and the REST response includes it under meta. |
| Editing the custom post type shows the classic editor and the type is absent<br>from the REST API. | Set `'show_in_rest' => true` on register_post_type and ensure `editor` is in<br>the supports array. | The block editor loads and `/wp/v2/{rest_base}` returns the type. |
