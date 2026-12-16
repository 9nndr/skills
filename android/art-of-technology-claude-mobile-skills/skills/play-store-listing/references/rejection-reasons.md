# Common rejection reasons and how to preempt them

The ranked list below is `[snippet]` — aggregated third-party analyses from 2026. **Google
publishes no official ranking.** Present the ordering as indicative, never as Google data, and
never quote the percentages to a user as fact.

Research date: 2026-08-05.

## Ranked causes

### 1. Crashes and performance — roughly 18–20% of rejections

A crash on the reviewer's device, a broken demo account, or a core feature that is unreachable in
the first few minutes.

**Preempt:**

- Read the **pre-launch report** and fix every crash before submitting. It runs on real Firebase
  Test Lab devices across Android versions you do not own.
- Test a **clean install** on a low-end device and on the oldest supported API level. Most
  reviewer crashes are first-run-only: missing permission handling, an empty-state screen that
  assumes data, a migration that only runs on upgrade.
- Test with **no network** and on a slow network. Reviewers frequently see the app before your
  backend has warmed up.
- Verify the demo account **the day you submit**. An expired test account reads as a broken app.
- Make the core feature reachable without an account if at all possible.

### 2. Privacy violations and Data safety mismatch — roughly 15–18%

Reviewers diff the privacy policy, the Data safety answers, and the runtime permission requests
against actual SDK and backend behaviour.

**Preempt:**

- Run the SDK audit in `references/app-content.md` after every dependency change.
- Check the **merged** manifest, not the source manifest.
- Confirm the privacy policy URL returns 200 and names the app.
- Declare the advertising ID if any ads or attribution SDK is present.
- Do not over-declare either — a declaration the app cannot justify invites questions.

### 3. Incomplete functionality and placeholders — roughly 12–15%

Lorem ipsum, dead buttons, "coming soon" screens, unimplemented menu items.

**Preempt:**

```bash
# placeholder text in strings and layouts
grep -rniE 'lorem ipsum|coming soon|placeholder|todo|fixme|test123|dummy' \
  app/src/main/res/values*/strings.xml app/src/main/res/layout/

# debug URLs and staging endpoints
grep -rniE 'localhost|10\.0\.2\.2|staging\.|\.dev\.|ngrok' app/src/main/
```

- Every navigation path must terminate somewhere real. Remove the entry point rather than
  shipping a dead screen.
- Every URL in the app — support, privacy, terms — must load.

### 4. Misleading metadata — roughly 10–12%

Screenshots showing features not in the build, stale UI, keyword-stuffed titles, fake ratings or
award badges in the icon or feature graphic.

**Preempt:**

- Regenerate screenshots from the **current** build every release where UI changed.
- No "#1", "Best", "Top rated" in the title. No star ratings drawn into the feature graphic. No
  "Editor's Choice"-style badges you were not given.
- No competitor names in the title, description, or keywords.
- The description must describe what the app does, not a list of search terms.

### 5. Policy violations

Deceptive behaviour, IP infringement, IAP circumvention, child endangerment, harassment, spam.

**Preempt:**

- **Use Google Play Billing for digital goods.** Linking out to your own payment page for
  in-app digital content is a payments-policy violation and a common cause of removal, not just
  rejection.
- Do not use another company's name, logo, or app icon likeness. Impersonation is judged on
  visual similarity, not intent.
- If the app has user-generated content: ship a reporting mechanism, a block function, and a
  stated moderation policy.

## Additional high-frequency causes

`[unverified]` unless noted:

| Cause | Preempt |
|---|---|
| Target API level below the Play floor | Hard block at upload, not a review rejection. From 2026-08-31: API 36 phone/tablet, 35 Wear/Automotive, 34 TV/XR `[verified: developer.android.com/google/play/requirements/target-sdk]` |
| Restricted permission with no approved declaration | `references/restricted-permissions.md` — prefer the narrower API |
| Missing or dead privacy policy URL | `curl -sSI <url>` before submitting |
| Impersonation — name or icon too close to an existing brand | Search Play for near-identical names before choosing one |
| `WRITE_EXTERNAL_STORAGE` / `MANAGE_EXTERNAL_STORAGE` misuse | Cap the former at `maxSdkVersion="28"`; replace the latter with SAF/MediaStore |
| Background location without core-feature justification | Foreground-only, or geofencing |
| IARC answers inconsistent with app content | Re-answer the questionnaire whenever content changes |
| Debug artefacts in a production build | No `android:debuggable="true"`, no cleartext traffic, no exported test components |
| Account or device abuse — reuse of a terminated developer identity | Nothing to do but not do it; terminated identities are matched across accounts, payment methods, and devices |
| Ads more mature than the app's content rating | Configure the ad network's content filtering to match the rating |

Pre-flight grep for debug artefacts:

```bash
bundletool dump manifest --bundle=app-release.aab | \
  grep -E 'debuggable|usesCleartextTraffic|android:exported'
```

## After a rejection

1. **Read the exact policy citation** in the Play Console message. Play rejections name the
   policy. Fix that specific thing.
2. **Do not immediately resubmit.** A resubmission that does not address the cited policy tends
   to be rejected faster and can escalate toward account-level enforcement.
3. **Reply in the Console** if the rejection is a misunderstanding — there is an appeal path, and
   it is the right route when the app genuinely falls into a permitted category you can evidence.
4. **Bump the `versionCode`** if you rebuild. Codes are permanently consumed.
5. Re-run this skill's full audit before resubmitting, not just the rejected item. Rejections
   often come in batches once a reviewer is looking closely.

Repeated rejections for the same cause are an account-health risk, not just a delay. Treat the
second rejection on one issue as a signal to stop guessing and change the approach.
