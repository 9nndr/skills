# Human-only: the honest list

Steps no agent can perform, with what the agent should prepare instead. Getting this list right is
what stops an agent from either (a) claiming to have done something it cannot, or (b) declaring a
release blocked on tooling when it is blocked on a person.

Marks: `[plugin: path]` — classification taken from that page in this plugin, inheriting its
confidence. `[unverified]` — reasoned here from the absence of an API. **Absence of an API is not
proven by failing to find one.** If you find one, this page is wrong; report it.

Four reasons a step lands here, and only these four:

1. **Legal identity or contract** — someone must be a legal party to it.
2. **Payment** — a card, a bank account, a fee.
3. **A Console form with no API** — the data exists only behind a browser session.
4. **A disclosure decision** — reversible in software, not in the world. Someone owns the
   consequence.

---

## 1. Accounts, identity, money

| Step | Reason | Latency | Agent prepares |
| :--- | :--- | :--- | :--- |
| Apple Developer Program enrolment | 1, 2 | Hours to days | The decision (individual vs organisation) and its consequences |
| **D-U-N-S number** for organisation enrolment | 1 | Days to weeks — the long pole | The fact that it is required, early enough to matter |
| Apple annual fee | 2 | — | — |
| **Agreements, Tax, and Banking** in App Store Connect | 1, 2 | Days, incl. bank verification | Nothing. Paid apps cannot ship until it is complete |
| Accepting an updated Apple agreement | 1 | Minutes, once noticed | The diagnosis — uploads and submissions fail oddly while one is outstanding `[unverified]` |
| Play Console account creation + registration fee | 1, 2 | — | Organisation vs personal, **before** they register |
| Play **identity verification** | 1 | Days; parallel with first review | The schedule impact `[plugin: skills/play-store-listing/references/launch-timeline.md]` |
| Adding users / granting Console roles | 1 | Minutes | The minimum role set — see `credentials.md` §1 for the Play grants a service account needs |

All `[unverified]` as API absences except the Play verification schedule, which is
`[plugin: skills/play-store-listing/references/launch-timeline.md]`.

**Say this out loud on a greenfield project:** an organisation Play account avoids the closed-testing
requirement that a new personal account triggers `[snippet]` in that same reference. It is a
five-minute conversation that saves three weeks, and it is only available before registration.

---

## 2. App records

| Step | Reason | Evidence |
| :--- | :--- | :--- |
| Create the Play app entry | 3 | *"The API cannot create an application. The app must exist in Play Console, with the package name already claimed"* `[plugin: skills/play-store-publish/references/service-account.md]`. Skipping it yields `404 No application was found for the given package name` |
| Create the App Store Connect app record | 3 | The record must exist with the bundle id on it; uploads match by bundle id plus version `[plugin: skills/app-store-publish/SKILL.md]`. Creating it is `[unverified]` as an API operation |
| Choose the bundle id / `applicationId` | 4 | Unchangeable afterwards, and case-sensitive `[plugin: skills/ios-build-sign/SKILL.md]` |

Registering the **bundle id in the Apple developer portal** is a different thing and *is* automatable
with a team key — see `automation-matrix.md` Phase 1. Do not conflate the portal identifier with the
App Store Connect record.

**Agent prepares:** the exact id, the app name, the primary language, the category, and a one-line
description — everything the creation form asks for, so the human fills it in once without
guessing.

---

## 3. Signing and key custody

| Step | Reason | Evidence |
| :--- | :--- | :--- |
| Enrol in Play App Signing | 3 | Required to publish an AAB `[plugin: skills/android-build-sign/references/play-app-signing.md]` |
| Register the upload certificate with Play | 3 | Console → Release → Setup → App signing |
| Upload-key reset after a lost key | 3 | *"request an upload key reset — the app signing key is unaffected"* `[plugin: skills/play-store-publish/SKILL.md]` |
| Create the App Store Connect API key `.p8` | 3 | Downloads **once**; Apple keeps no copy `[plugin: skills/app-store-publish/references/asc-api-key.md §1]` `[verified]` there |
| Decide to adopt `match` | 4 | Adoption **revokes existing certificates** `[plugin: skills/ios-build-sign/SKILL.md]` |
| Run `match nuke` | 4 | Revokes the team's certificates. An agent must never |
| Store a keystore or `.p8` in a password manager | 4 | Custody is a human responsibility |

**Agent prepares:** the `keytool` command with correct validity (Play requires the key valid until at
least **October 22, 2033** `[plugin: skills/android-build-sign/SKILL.md]`), the base64 encoding step,
and the list of secret names to paste into. It never chooses where the master copy lives.

---

## 4. Play App content forms

All of these live under Play Console → **App content**, all of them block production, and none has an
API this plugin found. Source for the whole section:
`[plugin: skills/play-store-listing/references/app-content.md]`, which is itself `[snippet]` /
`[unverified]` on the mechanics because Play Console Help was unreachable at its research time. The
Console's own App content page is the ground truth and shows exactly which forms are outstanding.

| Form | Blocks production | What the agent produces |
| :--- | :--- | :--- |
| **Data safety** | yes `[snippet]` | The complete answer sheet: every data type collected and shared, purpose, required-vs-optional, encryption-in-transit, deletion. Derived from `./gradlew :app:dependencies --configuration releaseRuntimeClasspath` and the **merged** manifest, not the source manifest |
| **Content rating (IARC)** | yes `[snippet]` | Which questions change if content changed; a flag if UGC, chat, or gambling mechanics were added, which invalidates previous answers |
| **Ads declaration** | yes `[unverified]` | Whether an ad SDK is in the bundle at all. Declaring "no ads" while shipping one is a straightforward rejection |
| **Target audience and content** | yes `[unverified]` | The Designed for Families consequences of any under-13 band, stated before they pick one |
| Privacy policy URL | yes `[unverified]` | The policy text, and `curl -sSI <url> \| head -n 1` proving 200 and not a redirect to a login page |
| News app | conditional | Whether the category triggers it |
| Financial features / health / government | conditional | Which feature triggers it |
| Data deletion | conditional | The in-app deletion path, which the agent **can** implement |

**The highest-value automation in this whole phase** is the SDK-versus-declaration diff. Reviewers
compare the privacy policy, the Data safety answers, and actual behaviour — the agent can produce all
three columns and mark every row that lacks a match. Nobody enjoys doing that by hand and it is the
top rejection cause.

---

## 5. Restricted permissions

`[plugin: skills/play-store-listing/references/restricted-permissions.md]` — the permission policies
there were largely readable at research time, so this section is better sourced than §4.

Filling in a Permissions Declaration Form means *"a human review, a justification, often a demo
video, and weeks of latency."* **Almost always the right move is the narrower API.**

| Permission | Agent's first move | Form needed then? |
| :--- | :--- | :--- |
| `QUERY_ALL_PACKAGES` | Replace with `<queries>` elements — no form, no review `[verified]` there | No |
| `ACCESS_BACKGROUND_LOCATION` | Confirm background location is a **core** feature; if not, remove it | Yes if kept, plus a demo video |
| `MANAGE_EXTERNAL_STORAGE` | Replace with the Storage Access Framework or MediaStore | No |
| `READ_MEDIA_IMAGES` / `_VIDEO` | Replace with the Android photo picker | No |
| SMS / Call Log group | Only for a registered default handler, requested **before** the permissions | Yes |
| `USE_EXACT_ALARM` | Prefer `SCHEDULE_EXACT_ALARM` gated on `canScheduleExactAlarms()` | No |
| Anything unused | Delete it — an unused permission is a free rejection | No |

So: the agent's job is **eliminating the form**, and that work is AUTO — it is a manifest edit plus a
code change. The form itself, and its demo video, are human. Never propose the form before proposing
the alternative.

---

## 6. Apple privacy and review inputs

| Step | Class | Evidence |
| :--- | :--- | :--- |
| **App Privacy** questionnaire in App Store Connect | HUMAN | Three buckets; third-party SDK collection counts as yours; answers updatable any time without a new submission `[plugin: skills/app-store-review/SKILL.md §3]` `[verified]` there. `[unverified]` as an API operation |
| Age rating questionnaire | HUMAN | `[plugin: skills/app-store-review/references/metadata-limits.md]` |
| Reviewer **demo account** creation | HUMAN | Must not expire `[verified]` there. Include an SSO login too if the app uses SSO |
| Entering demo credentials in **Sign-in required** | HUMAN | Structured fields, not the Notes field |
| Requesting **expedited review** | HUMAN | A web form; a limited privilege that can be revoked if abused |
| Apple's **new required-reason** request form | HUMAN | Only when no approved code covers the use case — never invent a code |
| Replying to App Review / filing an appeal | HUMAN | The agent drafts the text; a person sends it |

`PrivacyInfo.xcprivacy` and the `Info.plist` purpose strings are **not** on this list. They are files
in the repository and the agent writes them — see `automation-matrix.md` Phase 7.

---

## 7. Release-gate actions

| Step | Reason | Evidence |
| :--- | :--- | :--- |
| Press **Publish** under managed publishing | 4 | Approved changes do not go live until pressed — check this before diagnosing a "stuck" release `[plugin: skills/play-store-listing/references/launch-timeline.md]` |
| Apply for **production access** (new personal Play account) | 3 | After 12 testers / 14 days continuous `[snippet]` there |
| Recruit real testers | 1 | *"Testers must be real Google accounts on real devices. Emulators, bots, and duplicate accounts do not count, and Google does check"* `[snippet]` there |
| Choose the rollout percentage | 4 | The agent proposes 5–10%; the human owns it |
| Choose the release method | 4 | Manual / automatic / dated |
| Set / change **country availability** | 4 | `countryTargeting` is settable via the API for `inProgress` production releases `[plugin: skills/play-store-publish/SKILL.md]` — settable is not the same as yours to set |
| Choose the App Store **poster frame** | 3, 4 | Console-only; changing it after approval requires resubmission `[plugin: skills/store-preview-videos/SKILL.md]` |

---

## 8. Visibility

Grouped separately because these are the ones an agent is most likely to get wrong by being helpful.

| Toggle | Why it is human | Note |
| :--- | :--- | :--- |
| Making a repository public | 4 | `gh repo edit --visibility public` exists. That a CLI exists does not make the decision yours. Disclosure is irreversible in practice — the content is copied within minutes |
| Play listing unlisted → listed | 4 | Console |
| App Store availability / territories | 4 | Externally visible immediately |
| TestFlight **public link** creation | 4 | Anyone with the link can install, up to 10,000 `[plugin: skills/app-store-publish/SKILL.md §2]` |
| Promoting a track to `production` | 4 | See `idempotency.md` §2 |
| Removing a country from availability | 4 | Users in it lose updates |

Before any visibility change, state: what becomes visible, to whom, and what it takes to undo. If
"what it takes to undo" is "nothing, it is already copied", say that.

---

## The handover format

When work stops on a human step, produce this. It is the difference between a person doing it in two
minutes and a person asking three follow-up questions.

```
HUMAN — Play Data safety form                        blocks: production
Where:  Play Console → App content → Data safety
Why me: Console form, no API
Answers: release-notes/data-safety-answers.md  (12 rows, derived from the merged manifest)
Watch:  the advertising ID row — play-services-ads:23.x is in the bundle, so
        "Device or other IDs → Advertising ID" must be checked under BOTH
        Collected and Shared. This is the single most common mismatch.
After:  tell me and I will re-run /mobile-release:preflight to confirm.
```

Four lines and a pointer. Not a paragraph of apology, and never a claim that it was "prepared" when
no answer sheet was actually written to disk.
