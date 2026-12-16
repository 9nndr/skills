# Contributing

The most valuable contribution to this repository is not code. It is **a store rule that changed, with
the first-party source and the date you read it.**

Everything here is a claim about how Apple's and Google's release machinery behaves this month.
Screenshot dimensions get added and retired, privacy requirements gain enforcement deadlines, API
endpoints get deprecated, review guidelines get renumbered, and a `[verified]` line quietly becomes
wrong without anybody touching this repo. Finding one of those is a bug report, and a welcome one.

## Reporting

Use the [issue templates](https://github.com/Art-of-Technology/claude-mobile-skills/issues/new/choose).
There are three, matching the three things that actually go wrong:

- **Stale or wrong claim** — a fact in a skill that no longer holds. Needs the first-party URL and the
  date you read it. This is the highest-value report.
- **Bug** — a command or skill that does not behave as documented.
- **Companion listing** — add, correct, or remove an entry on
  [the companion list](docs/companion-skills.md). If you wrote a skill we list and want the wording
  changed or the entry gone, say so and it will be fixed; attribution errors are treated as bugs, not
  as requests.

## Confidence marks are mandatory

Every non-obvious factual claim carries one of three marks, and a new claim without one will be asked
for a mark in review:

| Mark | Means |
| :--- | :--- |
| `[verified]` | You read it off a primary vendor source. Say which, and the skill's header records the date. |
| `[snippet]` | You saw it only in a secondary source or a search excerpt. Plausible, unconfirmed. |
| `[unverified]` | Not confirmed anywhere. Include the check a reader should run before relying on it. |

**Do not smooth over an unknown.** A number you could not confirm is more useful marked
`[unverified]` with a way to get ground truth than presented as fact. Guessing to fill a table is the
one thing that makes these skills worse than nothing, because an agent will act on it.

If you change a claim, update the research date in that skill's **Confidence and freshness** section.

## Writing or changing a skill

Match what is already there rather than introducing a new shape:

- **Frontmatter:** `name`, `description`, `when_to_use`. The description is what an agent matches
  against, so it should name concrete APIs, commands, and error strings — not read like marketing.
  Keep it under 1024 characters.
- **A `## Contents` block** listing every H2 section, placed after the intro and `Process:` block.
  Verify the anchors resolve; GitHub's slug rules drop punctuation and turn a spaced em dash into a
  double hyphen.
- **`references/` for anything long.** `SKILL.md` should be the decision path and say which reference
  to load. Do not paste a 300-line table into it — an agent pays for every line whether it needs it
  or not.
- **Give the command, not the concept.** These skills exist because an agent guessing at
  `xcodebuild -exportArchive` flags produces a broken `.ipa`. Write the invocation that works.
- **Say where a step stops.** If something needs a human — a browser form, a payment, a legal
  identity — say so plainly instead of implying it can be automated. `skills/release-automation`
  owns that boundary; keep new skills consistent with it.

## Adding a companion skill

**We do not vendor, fork, or copy third-party skills.** To add one, add an entry to
`.claude-plugin/marketplace.json` pointing at the author's own repository, and a section in
`docs/companion-skills.md`. Record the license, and if it is not MIT, label that fact everywhere the
entry appears — the list is not uniformly open source and readers must not have to discover that at
install time. An entry with no license in the upstream repo does not get listed at all.

## Never commit a credential

The skills here tell people to create keystores, `.p8` keys, provisioning profiles, and service
account JSON. None of it belongs in a git repo, including this one. `.gitignore` blocks the usual
filenames as a backstop, but it is a backstop, not a control — check `git diff --cached` before you
commit. If you find guidance in a skill that would lead someone to leak a credential, that is a
security issue: see [SECURITY.md](SECURITY.md).

## Before you open a pull request

There is no build. Run these from the repo root:

```bash
# Manifests parse
python3 -c "import json; json.load(open('.claude-plugin/marketplace.json')); json.load(open('.claude-plugin/plugin.json'))"

# The doctor script is valid sh
sh -n bin/mobile-release-doctor

# Every skill is still discoverable and its frontmatter is readable
npx skills add . --list
```

If you touched a `## Contents` block or added a cross-document link, confirm the anchors and relative
paths still resolve.

## Commits and pull requests

- [Conventional commits](https://www.conventionalcommits.org): `docs(skills):`, `fix(ios-build-sign):`,
  `feat(marketplace):`. Imperative mood, no trailing period.
- One concern per pull request, and keep whole files in one PR — splitting a file's changes across two
  PRs is what creates merge conflicts.
- English in commits, PR descriptions, and all repository content.

## What is out of scope

`mobile-release` covers **build, signing, store publishing, and store assets**. App architecture,
SwiftUI, Compose, testing frameworks, and general code review are deliberately not here — several are
listed on [the companion page](docs/companion-skills.md) instead. A PR that grows the plugin sideways
into app development will likely be redirected there.
