---
parent-skill: rest-design
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/api/rest-design/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: REST API Design

## Notes

- **RFC 9457 supersedes RFC 7807 for problem details** _(PHP >=8.1)_ — Use the RFC 9457 problem-details media type (`application/problem+json`) for
error bodies; it obsoletes RFC 7807 but keeps the same field names, so existing
7807 payloads remain valid.
