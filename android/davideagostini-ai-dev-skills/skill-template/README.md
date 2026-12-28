# skill-template

A reusable starting point for creating new skills in this repository.

Use this folder as a copyable base when you want a new skill to follow the same structure and documentation style as the existing ones.

---

## Structure

```text
skill-template/
├── SKILL.md
├── README.md
└── references/
    ├── implementation.md
    ├── quality-checklist.md
    └── scope.md
```

---

## How to use it

1. Copy `skill-template/` into a new folder named after the skill.
2. Rename the frontmatter values in `SKILL.md`.
3. Replace the generic workflow text with the actual domain workflow.
4. Rewrite the reference files so they contain domain-specific guidance.
5. Update the root [README.md](/Users/davideagostini/Documents/Skills/README.md) to list the new skill.

---

## Authoring rules

- Keep `SKILL.md` operational: workflow, rules, guardrails, checklist.
- Keep deep technical detail in `references/`.
- Prefer a few focused reference files over one oversized document.
- Avoid hardcoding time-sensitive values unless they are clearly marked as examples.
- Use naming that matches the folder name exactly.

---

## Suggested optional additions

- `examples/` for sample prompts or example outputs
- `assets/` for reusable snippets or templates
- `scripts/` only if the skill genuinely depends on executable helpers
