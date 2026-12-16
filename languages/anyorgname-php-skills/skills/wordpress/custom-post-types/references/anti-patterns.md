---
parent-skill: custom-post-types
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress Custom Post Types

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Calling flush_rewrite_rules on every init | Flushing rebuilds the entire rewrite rule set and hits the database on each page load, causing a measurable performance regression sitewide. | Register the type on `init`, but flush only inside the activation callback (register_activation_hook) so it runs once. |
| Registering meta without a sanitize or auth callback | Unsanitized meta stores raw user input and, when exposed to REST, lets any authorized-to-edit user write arbitrary values, opening XSS and privilege issues. | Provide a `sanitize_callback` matching the declared `type` and an `auth_callback` that checks the editing capability for the object. |
| Using a generic, unprefixed post type key | Unprefixed keys collide with other plugins and themes that register the same name, silently overriding each other and corrupting queries. | Prefix the key with a short vendor slug (for example `acme_event`) to keep it unique across the site. |
