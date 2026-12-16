# Contributing app skills

This repository is a distribution catalog. Each release replaces it with copies
from the source repositories, so pull requests here are not merged.

## Where to open a pull request

Open app skill pull requests in [lusor-ai/lusor](https://github.com/lusor-ai/lusor):

- A new app skill goes in `skills-unverified/<app>/`.
- A change to a maintained app skill goes in `skills/<app>/`.

The [skills README](https://github.com/lusor-ai/lusor/tree/main/skills) there
explains the `SKILL.md` format, the scope rules and the `verification.json`
record. Lusor reviews each skill, verifies it on a real phone and moves it to
`skills/`. The next catalog release copies it here.

MCP and workflow skills go to
[lusor-ai/plugins](https://github.com/lusor-ai/plugins), under
`plugins/lusor/skills/`. The credit bounty below covers app skills only.

## Credit bounty

Lusor pays Lusor credits for app skill pull requests it merges:

| Pull request | Credits |
|---|---|
| A new app skill verified on a real phone: `SKILL.md` and `verification.json`, with a clean review and passing CI checks | 2,500 |
| A substantive flow or reference: a new `references/*.md` file, or substantial verified flow depth added to an existing app skill | 500 |

Lusor grants credits only after maintainer review and merge. Opening a pull
request earns nothing. In lusor-ai/lusor a pull request counts as merged when
Lusor applies it, as that repository's `CONTRIBUTING.md` describes.

Typo fixes, formatting-only edits, link fixes and duplicate new skill
submissions for apps already in `skills/` do not qualify. Substantive updates
and `references/*.md` files for existing skills qualify for the 500-credit tier.

Every pull request follows these rules:

- Real app navigation only. No CAPTCHA solving, no 2FA or SMS interception,
  no account or device fingerprint workarounds.
- No personal data, credentials, account names or internal session ids.
- No em dashes, en dashes or double hyphens in skill Markdown.
- The skill keeps its permission gates: the agent asks the user before it
  buys, books, orders, messages, posts or deletes anything.
- Every commit is signed off with `git commit -s`.

## Pull request checklist

Copy this checklist into your pull request description and tick each line:

```markdown
- [ ] The folder name matches the skill name (lower-case letters, digits and hyphens): `skills-unverified/<app>/` for a new skill, `skills/<app>/` for an update.
- [ ] `SKILL.md` has valid YAML front matter: `name`, `description`, `keywords`, `platform`, and `app_package`, `bundle_id` or both.
- [ ] `verification.json` records a passing run on a real phone, with no personal data, credentials or internal session ids.
- [ ] Any `references/*.md` files are flat, regular Markdown files: no subfolders, no symlinks.
- [ ] The skill files have no em dashes, en dashes or double hyphens and no security or CAPTCHA bypasses, and they keep the ask-before-acting gates.
- [ ] Every commit is signed off with `git commit -s` (DCO).
- [ ] Lusor workspace ID for the credits: <workspace ID, or "by email">
```

## Claim your credits

Put your Lusor workspace ID in the pull request description. To keep your
account details off GitHub, email support@lusor.ai instead, with a link to the
merged pull request and your Lusor account email. Lusor credits the workspace
after maintainer review and merge.
