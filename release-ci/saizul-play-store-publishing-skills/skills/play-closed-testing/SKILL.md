---
name: play-closed-testing
description: Plan, run and track the Google Play closed test that new personal developer accounts must pass before production access (currently at least 12 testers opted in for 14 continuous days), with a script that reads a tester CSV and reports who has qualified, who is still counting, duplicates and invalid emails, and the earliest date to apply for production. Also covers recruiting testers, the opt-in link, collecting feedback and answering the production access application questions. Use when the user mentions closed testing, 12 or 20 testers, 14 days, "apply for production access", a rejected production access application, or asks how to get testers for a new Play Console account. Not affiliated with Google.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; reads the CSV you give it.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play closed testing

Personal Play Console accounts created after November 2023 cannot publish to production until
they have run a closed test (currently 12 testers, each opted in for 14 continuous days) and
answered an application about it. Most delays come from testers who never really opted in,
left early, or from an application that shows no real testing. This skill prevents both.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "How do I get 12 testers?", "when can I apply for production?"
- "Play rejected my production access application"
- Checking a tester list or a spreadsheet of opt-in dates

## When not to use

- Choosing the account type (organization accounts skip this gate): `play-console-account`
- Rejections of a release or the app itself: `play-policy-appeal`

## Workflow

1. **Confirm the gate applies.** Personal account, created after 13 November 2023, no app in
   production yet. Organization accounts do not need it. Check the number in the Play Console
   dashboard; it shows the current requirement.
2. **Set up the track** (see [references/closed-test-playbook.md](references/closed-test-playbook.md)):
   a closed testing track with an email list or Google Group, a release that passed review,
   and the web opt-in link shared with testers. Testers must accept via the opt-in link with the
   same Google account that is on the list, then install from Play.
3. **Recruit 15-20 testers**, not exactly 12: people drop out, and a tester who leaves stops
   counting. Real users of the target audience are best; tester-exchange groups work but give
   weak feedback.
4. **Track opt-ins.** Keep a CSV with `email,opted_in,opted_out` and run:
   ```bash
   python3 scripts/closed_test_tracker.py testers.csv
   python3 scripts/closed_test_tracker.py testers.csv --today 2026-12-20 --json
   ```
   Exit code 0 means the requirement is met on that date. The report lists the earliest apply
   date and how many testers are still needed if the pool is too small.
5. **Make the test real.** Ship at least one or two updates during the 14 days based on tester
   feedback, and keep notes (what was reported, what changed). Play's application asks about
   this and short or vague answers are a common reason for refusal.
6. **Apply for production access** from the dashboard once qualified. Draft answers using the
   question guide in the playbook: who the testers were, how they were recruited, what feedback
   came in, what changed, and why the app is ready.
7. **If refused**, read the reason, extend the test with more engaged testers and new updates,
   then reapply. Do not create a new account to avoid the gate.

## Output

```text
Closed test status on 2026-12-20: 9/12 testers have 14+ continuous days (16 active)
Not met yet. Earliest apply date: 2026-12-23
Buffer: fine
Next: ship build 1.0.3 with the login fix testers reported, then apply on 23 Dec.
```
