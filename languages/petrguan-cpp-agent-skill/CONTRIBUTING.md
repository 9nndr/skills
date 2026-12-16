# Contributing to C++ Expert Skill

Thanks for your interest in improving this skill. Contributions that make C++ guidance clearer, more accurate, and more up to date are welcome.

## About Agent Skills
Agent Skills are structured prompt assets with:
- A `SKILL.md` file that defines behavior and checklists
- Reference files that provide focused guidance for specific topics

## Recommended Workflow (Skill Creator)
If you use the `skill-creator` skill, you can:
- Propose changes in plain language
- Have the skill generate or refine `SKILL.md` and reference content
- Review for C++ accuracy and consistency

## Alternative Workflows
### Claude without skill-creator
- Make changes directly in `SKILL.md` or `cpp-expert-skill/references/`
- Keep content concise and focused on modern C++

### Manual edits
- Edit Markdown files directly
- Ensure headings and checklists stay consistent

## Types of Contributions
- Fix incorrect C++ guidance
- Add new modern C++ patterns or idioms
- Improve clarity in checklists
- Expand reference files with specific C++ patterns
- Improve documentation in README or this guide

## Quality Standards
- Modern C++ content only (C++17/20)
- Avoid build system or tooling instructions
- Avoid project structure mandates
- Use modern idioms and flag deprecated patterns
- Prefer clear, direct language over opinionated phrasing

## Pull Request Process
1. Fork the repo (or branch if you have access).
2. Make changes in a focused scope.
3. Ensure `SKILL.md` and references remain consistent.
4. Open a PR with a short summary and test notes.

## Development Setup
- Standard Markdown editing is sufficient.
- If you add or rename reference files, the README structure is auto-synced via GitHub Actions.

## Resources
- Agent Skills documentation: https://docs.anthropic.com/en/docs/claude-code/agent-skills
- C++ reference: https://en.cppreference.com/

## Code of Conduct
Be respectful and constructive. Assume positive intent and focus on improving the quality of C++ guidance.
