# Changelog

## Unreleased

### Breaking

- Repository renamed from `claude-skills` to `design-skills`.
- Skills moved from `skills/<name>` to `design/<name>`, `dev/<name>` or `extras/<name>`. Old folder URLs no longer resolve.
- Marketplace renamed to `design-skills`. Plugins installed as `<name>@claude-skills` need to be removed and installed again.

### Fixed

- Marketplace manifest now passes `claude plugin validate`.
- `sync-references` detects `.agents/skills` and category folders.
