# Planning an app before building it

Use this before the first line of code, or when the user has only an idea. The output is a one-page plan the user
agrees to, saved as `PLAN.md` in the project root. It stops the common waste: building the wrong thing, or a thing
that Play will not accept, or that needs a backend nobody budgeted for.

Ask in one message, not one question at a time. Offer a default for every question the user may not know. Treat
the answers as the user's words; do not invent users, markets or numbers.

## 1. The idea in one sentence

"<App> helps <who> to <do what> so that <result>." If it will not fit one sentence, it is two apps: pick one.

## 2. Who it is for

- The main user, in one line (age range, situation, device). A second user type only if the app needs both.
- Countries and languages at launch. This drives text, currency, store listing and the legal work (`play-store-launch.md`,
  `security-and-privacy.md`). Children, health or finance data change the rules: say so now.
- Accessibility needs worth designing for from day one (large text, screen reader, one-handed use).

## 3. Why this and not an existing app

Look at three to five apps that do the same job (Play Store, user reviews). Write for each: what it does well, what
reviews complain about. The plan's value is one or two gaps the app fills. If the user has no gap, say so kindly;
a clone with no angle rarely gets installs. Do not invent competitors: search, or ask the user.

## 4. Features in three piles

| Pile | Rule |
| --- | --- |
| Must (version 1) | The app is useless without it. Aim for 3 to 5 items |
| Later | Wanted, but version 1 works without it |
| Never (for now) | Said out loud so it stops coming back |

For each "Must" item write one line of what done looks like, in words the user can check on a phone. Mark the ones
that need Android APIs or services, because they carry the risk:

- notifications or exact alarms (`notifications-and-alarms.md`), widgets, camera, location (`permissions.md`)
- accounts, sync or a server (`auth-sync-and-backend.md`), paid APIs (needs a backend, never a key in the app)
- payments (`billing-and-subscriptions.md`)

Check the starter (`templates/starter/`) and the recipes (`recipes/`) first: search, swipe to delete, tabs, photos,
reminders, CSV and a second language are already written and tested.

## 5. How it makes money, if it should

Pick one and write why: free, paid up front, subscription, one-time unlock, ads, or none (a hobby app is fine).
Subscriptions and anything with a server have running costs: list them (a monthly figure the user can accept).
Play takes a fee and needs a payments profile; `monetization-and-growth.md` has the models, fees and taxes.

## 6. Data and privacy

What the app stores, where (on the phone only, or a server), and what leaves the device. This decides the Play data
safety form and the privacy policy. "Nothing leaves the phone" is the best answer when it is true.

## 7. Milestones

Each milestone ends with something the user can run on a phone:

1. **Skeleton**: project from the starter, main screen, data model, tests green, installed on an emulator.
2. **Core**: the "Must" features, each as a vertical slice (data, rules, UI, tests).
3. **Polish**: empty states, errors, dark theme, accessibility, narrow screens, the second language if any.
4. **Release candidate**: R8 release build checked on an emulator, signing, store listing, data safety form.
5. **Closed test, then production** (`play-store-launch.md`). Personal developer accounts need a closed test with
   a minimum number of testers for a minimum number of days before production: check the current numbers and start
   that clock early.

Give each milestone a rough size (hours or evenings) only if the user asks; do not promise dates.

## 8. Risks and open questions

Three to five lines: what could block the launch (a permission Play reviews strictly, a policy, an API cost, a
dependency on one person's account), and what the user still has to decide. Each risk has a first step to reduce it.

## PLAN.md template

```markdown
# <App name>
One sentence: ...
Users: ...   Countries/languages: ...   Special rules (kids, health, money): ...
Gap vs existing apps: ...

## Features
Must: 1. ...  (done when ...)
Later: ...
Never: ...
Android parts with risk: ...

## Money
Model: ...   Running costs: ...

## Data and privacy
Stored: ...   Leaves the device: ...

## Milestones
1. Skeleton  2. Core  3. Polish  4. Release candidate  5. Closed test, production

## Risks and open questions
- ...
```

Show the plan, change what the user disagrees with, and only then start milestone 1 (workflow A in `SKILL.md`).
Keep `PLAN.md` current: when a decision changes, edit the file in the same change.
