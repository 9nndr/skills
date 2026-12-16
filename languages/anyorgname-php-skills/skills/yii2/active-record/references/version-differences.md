---
parent-skill: active-record
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/active-record/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Yii2 Active Record

## Notes

- **Active Record class references need PHP 5.5+ ::class** _(PHP >=7.4)_ — Use the `Model::class` constant in relations and queries; it works on every PHP version Yii2 supports (7.4 through 8.x), unlike older string class names.
