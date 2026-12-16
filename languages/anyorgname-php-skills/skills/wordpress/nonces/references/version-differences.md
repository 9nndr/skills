---
parent-skill: nonces
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress Nonces

## Notes

- **Nonce lifetime is filterable via nonce_life** _(PHP >=7.4)_ — The default nonce lifetime is one day, implemented as two 12-hour ticks, and
has been adjustable through the `nonce_life` filter across all supported
WordPress versions; wp_verify_nonce has returned 1 or 2 for valid nonces since
WordPress 2.0.
