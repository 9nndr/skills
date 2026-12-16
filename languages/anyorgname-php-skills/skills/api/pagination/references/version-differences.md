---
parent-skill: pagination
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: API Pagination

## Notes

- **The Link header format is standardized by RFC 8288** _(PHP >=8.1)_ — When returning pagination links in the HTTP `Link` header, use the RFC 8288 web
linking format with `rel="next"` and `rel="prev"`; the same relations also work
inside a JSON links block.
