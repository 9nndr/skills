# Contributing

Start with [the operating decisions](docs/decisions/0001-toolkit.md). Propose contract changes
before implementation. Use a small reproducible case and preserve a correct control. For new skills
follow [the authoring guide](templates/skill.md), add evaluation coverage and update the catalog.

Runtime Markdown links use simple relative file paths with no spaces, fragments or reference
definitions. Keep required links acyclic. Name related optional skills in plain code. Use external
URLs for further reading only. The exporter currently supports Markdown-only skills. Update it and
add tests before introducing assets or scripts inside skills.

Run sh scripts/check.sh. Review the full diff for private content, unsafe instructions and
third-party terms. Keep change notes under Unreleased. Use Conventional Commits when authorized.
Include scope, verification evidence and remaining limitations with a proposed change.
