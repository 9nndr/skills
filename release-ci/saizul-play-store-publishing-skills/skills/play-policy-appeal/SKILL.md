---
name: play-policy-appeal
description: Handle Google Play policy rejections, removals, warnings and account suspensions - read the Play Console policy email or Policy status page, identify the exact policy and evidence, decide between fixing and resubmitting or appealing, build a fix checklist (metadata, Data safety, permissions, deceptive behaviour, impersonation and intellectual property, user generated content, ads, financial services, target API level, broken functionality), and draft a short, factual appeal or reviewer note. Use when the user pastes a rejection email, says their app or update was rejected, removed or suspended, asks how to appeal a Play decision, or asks what an Issue found message means. Not legal advice; not affiliated with Google.
license: MIT
compatibility: No script. Uses the Play Console Policy status page and Help Center as sources of truth.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play policy rejection and appeal

Most rejections are fixable in one resubmission when the exact issue is found and fixed
everywhere it appears. Appeals work when the reviewer was wrong and you can show why. Repeated
violations and new accounts created to get around enforcement put the whole developer account at
risk, so get it right the first time.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- The user pastes a "Your app has been rejected" or "Action required" email
- An app was removed or the account got a warning, strike or suspension
- "Should I appeal?", "write an appeal to Google Play"

## When not to use

- Preparing a first submission without a rejection: the specific skill
  (`play-data-safety`, `play-permission-declarations`, `play-store-listing-aso`)
- Closed test or production access refusals for new personal accounts: `play-closed-testing`

## Workflow

1. **Collect the facts.** The full email, the Policy status page entry (Play Console > Policy and
   programs > Policy status), app version code, the track, and any screenshot Play attached.
   Note the deadline if one is given.
2. **Name the policy and the evidence.** Quote the policy name and the "Issue found" text. Map
   it with [references/rejection-map.md](references/rejection-map.md) to where the problem
   usually lives (listing text, screenshots, Data safety, manifest, in-app behaviour, SDK).
3. **Decide: fix or appeal.**
   - Fix and resubmit when the finding is plausible, even partly. This is faster than an appeal.
   - Appeal only when the app does not do what is described and you can show it (screenshots,
     video, code paths, documents such as licences or trademark permission).
   - Account suspension or termination: appeal once, carefully, with the full facts. Never open
     a new account to republish.
4. **Fix everywhere.** Apply the checklist for that policy to every place it can appear: all
   languages of the listing, all screenshots, every track (including old releases still active
   in closed or internal tracks), and the merged manifest. Bump the version code.
5. **Write the note or appeal** from the template in the reference: what Play found, what you
   changed (or why it does not apply), where the reviewer can verify it, test account details if
   login is needed. Short, polite, factual; no anger, no threats, no claims you cannot prove.
6. **Submit and track.** The user submits the update or appeal in Play Console. Record the date,
   the policy, the change and the result in a simple log so a repeat issue is handled faster.

## Output

```text
Policy: User Data - Data safety section (Issue: app collects Device or other IDs not declared)
Cause: AdMob SDK sends the advertising ID; Data safety says no data collected.
Decision: fix and resubmit (no appeal).
Fix: declare Device or other IDs (collected, shared, Advertising/Analytics); add AdMob to privacy policy;
deactivate old release 12 still active on the internal track; resubmit as version 15.
Reviewer note: drafted below (85 words).
```
