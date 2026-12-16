---
parent-skill: rest-api
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress REST API

## Notes

- **Application passwords built in since WordPress 5.6** _(PHP >=7.4)_ — Application passwords ship in core from WordPress 5.6 and require HTTPS by
default; before that, external clients needed a third-party auth plugin such as
Basic Auth or JWT.
- **permission_callback required since WordPress 5.5** _(PHP >=7.4)_ — Since WordPress 5.5 a route registered without a permission_callback triggers a
doing_it_wrong notice; earlier versions silently allowed it, which produced
accidentally public endpoints.
