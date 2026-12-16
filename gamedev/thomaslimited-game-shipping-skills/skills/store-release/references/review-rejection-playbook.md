# Review rejection playbook

## Process

1. **Read the guideline number.** Apple always gives one; Play gives a policy name. Everything
   else in the message is context.
2. **Reproduce the reviewer's path.** They usually include a screenshot and the device. Most
   rejections are real; assume the bug exists before assuming the reviewer erred.
3. **Fix the cause, not the symptom.**
4. **Reply in Resolution Center / Play Console appeal** stating what changed, in two or three
   sentences. Attach a short screen recording when the fix is a flow.
5. Resubmit. If you genuinely believe the rejection is wrong, say so once, politely, with
   evidence — and be right.

Never resubmit an unchanged binary with a longer argument. That is how a rejection becomes a
pattern on your account.

## Apple — the frequent ones

| Guideline | Rejection | Fix |
|---|---|---|
| **2.1 App Completeness** | reviewer could not log in, or hit a placeholder | working demo account in Review Information; no "coming soon" screens |
| **3.1.1 In-App Purchase** | digital content sold outside IAP, or no Restore button | route all digital content through IAP; add a visible Restore control |
| **4.8 Login Services** | social login without Sign in with Apple | add Sign in with Apple |
| **5.1.1(v) Account Deletion** | no in-app deletion path | in-app deletion; revoke Apple tokens on delete |
| **5.1.1 Data Collection** | permission prompt with a vague reason, or data collected without need | specific `NS*UsageDescription`, ask at the moment of use, stop collecting what you do not use |
| **2.3.x Accurate Metadata** | screenshots show features the app lacks | recapture from the actual build |
| **4.3 Spam** | too similar to your own other apps | consolidate, or differentiate substantively |
| **1.3 Kids Category** | behavioural ads or an external link without a gate | remove tracking ads; gate outbound links and purchases |
| **2.5.x Software Requirements** | private API, deprecated capability, or a missing iPad build | build against the current SDK; supply iPad screenshots if iPad-compatible |

## Google Play — the frequent ones

| Policy | Rejection | Fix |
|---|---|---|
| **Data safety mismatch** | declaration does not match SDK behaviour | re-derive the form from the SDKs actually shipped; ad SDKs share data with third parties |
| **Target API level** | below the current requirement for new uploads | raise `targetSdkVersion` |
| **Permissions** | a sensitive permission without a declared use, or with no in-app need | remove it; if it is genuinely needed, file the declaration form with a demo video |
| **Families policy** | non-certified ad SDK, or ads not age-appropriate | switch to a self-certified SDK version; set child-directed tags and max ad content rating |
| **Deceptive listing** | screenshots or description not matching the app | recapture and rewrite |
| **Account deletion** | no web deletion URL declared | publish one and declare it in Data safety |
| **Background location / restricted APIs** | used without justification | remove, or justify with the declaration form |
| **Repetitive content / low quality** | thin clone-like app | substantive functionality |

## Kids' and family apps — the recurring trap

A children's app touches almost every strict policy at once: ads certification, data collection,
parental gates, age declarations, purchase gating, and (Apple) the Kids Category rules. The
efficient approach is to design for the strictest one from the start:

- no personal data, no accounts
- no ads at all, or only certified, non-personalized, `G`-rated rewarded ads
- every purchase and every external link behind a parental gate that a young child cannot solve
- declarations in both consoles that exactly match the above

Retrofitting this after a rejection typically means removing an SDK, which means a new build,
which means another review cycle.

## Prevention: the pre-submission dry run

Twenty minutes, before every first submission of a version:

- [ ] Install the **release** artifact on a clean device — not the debug build, not an upgrade
- [ ] Walk the path a reviewer takes: first launch, permissions, sign-in, the paid thing, the
      thing your release notes mention
- [ ] Confirm every permission prompt has an honest, specific reason string
- [ ] Confirm the demo account works on that clean device, right now
- [ ] Open the listing screenshots side by side with the running app — do they match?
- [ ] Re-read your own Data safety / privacy labels against the SDK list in the build
- [ ] Confirm the privacy policy and (if you have accounts) the deletion URL load externally

Most rejections are caught here, for the cost of one coffee rather than one review cycle.
