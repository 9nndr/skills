# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | personal vs organization account, D-U-N-S, client apps, app transfer, developer access | `play-console-account` |
   | closed test, 12 testers, 14 days, production access application | `play-closed-testing` |
   | title, short or full description, ASO keywords, screenshots text, metadata rejection | `play-store-listing-aso` |
   | Data safety form, privacy policy, account deletion, what an SDK collects | `play-data-safety` |
   | restricted permissions, declaration forms, prominent disclosure, foreground services | `play-permission-declarations` |
   | rejection, removal, warning, suspension, appeal | `play-policy-appeal` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Not affiliated with Google and not legal advice. Policies change: say "at the time of writing"
  and point to the Play Console Help Center for current rules.
- Never submit forms, releases or appeals, pay fees, or sign in to Play Console on the user's
  behalf. Prepare the text; the user submits it.
- Never ask for or handle Google account passwords, 2-step codes or signing keystore passwords.
  For client work, use Users and permissions invitations.
- Never invent testers, feedback, ratings, download counts, awards or documents. Misleading
  declarations risk the whole developer account.
- Do not edit the user's manifest, Gradle files or listing files unless asked; propose changes first.
- Verify every script finding by reading the code or text; pattern matching has false positives.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.10+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com` emails and fake package names in fixtures.
