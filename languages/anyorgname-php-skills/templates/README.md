# Templates

Skeletons for authoring new skills. The fastest path is:

```bash
node packages/cli/bin/php-skills.mjs init <pack>/<name>
```

which scaffolds `_skill.yaml`, a starter atom, a graph fragment, and an eval
scenario. The files here document the **shape** each tier expects — copy the
matching `_skill.example.yaml` and follow [../docs/AUTHORING.md](../docs/AUTHORING.md).

| Tier | Skeleton | Decision Engine | Min atoms (guide) |
|------|----------|-----------------|-------------------|
| 1 | `skill-tier-1/_skill.example.yaml` | Not required | 3 triggers, 2 anti-triggers, 5 rules, 3 pitfalls, 3 anti-patterns, 1 recipe, 1 example |
| 2 | `skill-tier-2/_skill.example.yaml` | Required (tree ≥4, matrix ≥3, table ≥5) | Tier-1 set + engine + 5 checklist + 2 recipes |
| 3 | `skill-tier-3/_skill.example.yaml` | Required (≥1 per sub-domain) | Tier-2 set + ≥3 example edge cases + ≥5 recipes |

`reference-files/reference-header.md` is the mandatory header block (§8.2) the
compiler emits at the top of every generated reference file.
