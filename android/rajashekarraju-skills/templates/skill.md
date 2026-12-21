# Authoring a skill

Start from a recurring task or observed failure. Search existing descriptions for overlap. Prefer
extending an existing topic when the same decision owns both.

Add a skill only when it offers demonstrable value beyond an ordinary prompt, prevents recurring
mistakes or supplies specialized reusable knowledge. Retire redundant workflows when preserving
them offers no meaningful benefit.

Use the following header shape, replacing the example name and description. The directory name must
match. Descriptions are single-line, JSON-quoted YAML strings.

```yaml
---
name: inspect-recovery
description: "Use when investigating a missed recovery after interruption. Cosmetic changes are outside this skill."
license: Apache-2.0
metadata:
  author: Raj
---
```

Add a title, links to the delivery agreement and focused guidelines, then Procedure and Evidence as
level-two headings. Give a bounded process, a stopping condition, a negative control and an
observable verification requirement. See [an example](../skills/investigate-bug/SKILL.md).
