# AGENTS.md

## Scope
- This repo is a Symfony 8.1 skill pack, not an application.
- Keep changes aligned with the official Symfony docs and the existing skill router style.

## Repo layout
- `skills/<skill-name>/SKILL.md` is the router file for each skill.
- `skills/<skill-name>/references/*.md` holds the detailed, on-demand docs.
- Keep `SKILL.md` short and deterministic; put examples and detail in `references/`.

## What to preserve
- Target Symfony 8.1 / PHP 8.2+.
- Keep router instructions numbered, imperative, and anti-loop focused.
- Do not add extra abstractions, heuristics, or speculative guidance.
- Prefer exact Symfony FQCNs and verified examples over generic advice.

## Editing rules
- When updating a skill, fix the router and the matching reference together if needed.
- Do not open or rewrite every reference file for a small change; touch only the relevant ones.
- If repo docs and executable sources conflict, trust the executable source or the current skill file structure.

## Verification
- Check that any new or edited skill still points to exactly one relevant reference per task path.
- Keep the README and skill descriptions consistent with the actual file layout and supported Symfony version.
