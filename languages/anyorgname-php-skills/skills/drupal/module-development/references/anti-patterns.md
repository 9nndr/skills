---
parent-skill: module-development
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Drupal Module Development

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Heavy business logic in the .module file | Procedural .module code is untestable and cannot use dependency injection, so it accretes into an unmaintainable tangle. | Keep the `.module` file to thin hook stubs that delegate to injected services holding the real logic. |
| Editing contrib or core files directly | Direct edits are overwritten on the next update and silently reintroduce the original behavior or bugs. | Alter behavior from your own module via hooks, event subscribers, or service decoration, and track upstream fixes as composer patches. |
| Using \Drupal::service() inside injectable classes | The static accessor hides dependencies, prevents unit testing, and couples the class to the global container. | Declare the dependency as a constructor argument in .services.yml or resolve it in `create()`. |
