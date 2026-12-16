# App Review notes, demo accounts, and appeals

Confidence marks: `[verified]` = read off a primary Apple page on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

---

## 1. The fields

`[verified: https://developer.apple.com/help/app-store-connect/reference/app-review-information/]`

| Field | Contents |
|---|---|
| **Contact** | Name, email, phone — for the App Review team if they need more information |
| **Notes** | **"The Notes field can contain up to 4000 bytes."** Include anything needed to test: app-specific settings, test registration or account details. **If your app delivers streaming video over cellular, enter a test stream URL.** |
| **Sign-in required** | Username and password for a demo account. If the app uses SSO (Facebook and similar), include the demo login for that service. **"The demo account is used during the App Review process and must not expire."** Additional accounts go in Notes |

**Attachment.** Apple's reference page does not list an attachment field, but Apple's guidance
elsewhere is to attach partnership documentation or authorization files and describe them in Review
Notes `[snippet]`. If the app needs a licence, a partnership letter, or a regulator's authorization,
attach it — a reviewer will not go looking.

**4000 bytes, not characters.** Accented characters, CJK, and emoji cost more than one byte each. A
note that renders as 3,000 characters can exceed the limit. Keep it in plain ASCII where possible.

---

## 2. Demo accounts

- The account **must not expire** `[verified]`. Not a 30-day trial account, not a seat that gets
  reclaimed, not a password on a rotation policy.
- It must reach the **same features a real user gets**. An account with a reduced feature set makes
  the app look incomplete (guideline 2.1).
- If the app uses SSO, supply a working login for **that provider**, not just your own account
  system `[verified]`.
- If a demo account is genuinely impossible for legal or security reasons, a **built-in demo mode is
  permitted only with Apple's prior approval**, and must show full features and functionality
  `[verified: 2.1]`. Get the approval first; do not submit a demo mode and explain afterwards.
- Give more than one account when roles matter (admin vs member), with the extras in Notes
  `[verified]`.

Check the account works from a device that has never seen the app, on a network outside your office,
the day you submit. A demo account that only works behind your VPN is the same as no demo account.

---

## 3. A Notes template

```
DEMO ACCOUNT
  Provided in the Sign-in required fields. It does not expire.
  A second account with admin role: admin-review@example.com / <password>

HOW TO REACH EACH FEATURE
  Scan a receipt      Home tab → Scan (requires camera; on-device only, nothing uploaded)
  Background sync     Create a note offline, reconnect — it appears on a second device in <1 min
  Subscription        Settings → Upgrade. Sandbox purchases enabled.
                      Restore Purchases is at the bottom of that sheet.
  Account deletion    Settings → Account → Delete Account (guideline 5.1.1(v))

WHY THIS IS NOT A VIOLATION
  <see section 4>

WHAT CHANGED SINCE THE LAST SUBMISSION
  Rejection of 2026-07-28 (guideline 5.1.1(v)) is addressed: account deletion now
  ships at Settings → Account → Delete Account and removes server-side data within 24h.

CONTACT
  Sam Reviewer, review@example.com, +1 555 000 0000 — reachable during review hours.
```

Keep it scannable. A reviewer reads dozens of these a day; prose paragraphs get skimmed and the
detail you needed them to see gets missed.

---

## 4. Explaining a feature that looks like a violation

This is the paragraph that most changes outcomes. A reviewer who has to reconstruct your reasoning
unaided will reject and let you explain on appeal — which costs a full review cycle.

Structure it in four moves:

1. **Name the guideline yourself.** "This may look like a 3.1.1 issue."
2. **State the fact that resolves it.** "The one-off unlock is a physical product shipped to the
   user; digital content is unaffected."
3. **Point at the evidence in the build.** "Settings → Orders shows the shipping address collected
   at purchase."
4. **Offer the documentation.** "The fulfilment agreement is attached."

Worked examples:

> **Looks like 4.2 minimum functionality.** The app renders our web dashboard in a `WKWebView` on
> the Reports tab only. Everything else is native: offline note capture (works in airplane mode —
> please try it), a home-screen widget, a share extension, and Siri intents for "add a note". The
> webview is one screen of nine.

> **Looks like 5.1.1 excessive data collection.** The Contacts permission is requested only from
> Share → Invite, is optional, and the app is fully usable if it is declined. We do not upload the
> address book; only the single selected contact's email is sent, at the moment of sending.

> **Looks like 3.1.1 external purchase.** The "Manage billing" link in Settings opens our website
> for **enterprise seat administration**, which is not an in-app purchase of digital content. All
> consumer upgrades go through StoreKit — Settings → Upgrade.

---

## 5. After a rejection

- **Reply to App Review messages in App Store Connect.** Replying with the fix or the explanation is
  usually faster than resubmitting `[verified: the reply mechanism exists]`.
- If the rejection is a misunderstanding, answer it directly and point at the exact screen. If it is
  correct, fix it and say in Notes what changed — see the template's last block.
- **Appeals** go to the App Review Board `[verified: the mechanism exists]`. Appeal a
  disagreement about the guidelines, not a factual finding you could just fix.
- Some rejections carry a standard questionnaire the reviewer will send (face-data usage, for
  example). Answering with pre-drafted, accurate text in one reply saves a cycle; answering
  approximately costs several.

---

## 6. Timing and expedited review

- "On average, **90% of submissions are reviewed in less than 24 hours**" `[snippet]` — Apple's App
  Review page did not render a body to this session's fetcher, so this is second-hand. Plan against
  a few days, not against 24 hours.
- **Expedited review** may be requested for extenuating circumstances `[snippet]`:
  - fixing a **critical bug** — include reproduction steps against the version currently on the App
    Store, not against your local build; or
  - launching to coincide with an **event you are directly associated with** — name the event, its
    date, and your association.
  - Request form: `https://developer.apple.com/contact/app-store/?topic=expedite`.
- It is a limited privilege that can be revoked if abused `[unverified]`. Spend it on outages and
  contractual launch dates, not on schedule slips.

---

## 7. Before you submit

- Demo account tested from a clean device, off your network, today.
- Every backend the app touches will stay up for the whole review window.
- Notes under 4000 **bytes** — check with `python3 -c "print(len(open('notes.txt','rb').read()))"`.
- Contact phone number reaches a person during review hours in your timezone.
- Any attachment named and explained in the Notes body.
