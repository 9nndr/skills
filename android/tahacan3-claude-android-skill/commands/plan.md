---
description: Plan an Android app before building it (idea, users, features, money, privacy, milestones) and save PLAN.md
argument-hint: "[app idea]"
---

Plan a new Android app with the user before any code is written. Load the `android` skill first and follow
`${CLAUDE_PLUGIN_ROOT}/skills/android/references/planning.md`.

The idea so far: $ARGUMENTS

1. If the idea is empty or vague, ask for it in one message, with a suggested default for each question the user
   may not know. Do not ask one question at a time.
2. Look at the code folder first: if there is already a project, plan the change, not a new app.
3. Research similar apps only with real search or the user's input; never invent competitors, numbers or fees.
4. Write `PLAN.md` in the project root from the template in the reference, in the user's language for the
   conversation and English for identifiers. Keep it to one page.
5. Show the plan, change what the user disagrees with, and ask whether to start milestone 1 with `/android:new-app`.

Do not create the project, commit or push without the user's OK.
