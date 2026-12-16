---
name: play-console-account
description: Decide which Google Play Console developer account should publish an Android app and set it up correctly - personal vs organization account, D-U-N-S number, identity and contact verification, the closed-testing requirement that applies to new personal accounts, and how an agency or freelancer should publish a client's app (client-owned account with user permissions, or publish now and transfer the app later with the Play Console app transfer flow). Use when the user asks which Play Console account to create, whether they need a D-U-N-S number or an organization account, why Play asks for 12 testers, how to publish an app for a client, how to give a developer access to a Play Console account, or how to move or transfer an app to another developer account. Not affiliated with Google.
license: MIT
compatibility: No script. Policies change; confirm details in the current Play Console Help Center before acting.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play Console account and app ownership

The account that publishes an app owns it: the listing, the reviews, the signing key held by
Play App Signing, the subscriptions and the policy record. Choosing the wrong one costs weeks
(a closed test you did not need, or a transfer later). This skill picks the right account and
lays out the setup steps.

Google changes these rules often. State facts as "at the time of writing" and send the user to
the Play Console Help Center for the current wording before they pay or submit anything.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Personal or organization developer account?", "do I need a D-U-N-S number?"
- "Why does Play want 12 testers for 14 days before production?"
- "I'm building an app for a client, whose account should publish it?"
- "How do I give my developer access without sharing my password?"
- "Transfer this app to the client's (or a new company's) account"

## When not to use

- Running the closed test itself and counting tester days: `play-closed-testing`
- Store listing text: `play-store-listing-aso`
- A rejection or suspension that already happened: `play-policy-appeal`

## Workflow

1. **Ask four questions** before recommending anything:
   - Who should own the app legally and long term (a person, a registered company, a client)?
   - Is there a registered business with an address that matches its official records?
   - Will the app handle money, health, loans, government or other sensitive services?
     Several of those categories expect or require an organization account.
   - Is this the first app on the account, and when must it be live?
2. **Recommend an account type** using [references/account-types.md](references/account-types.md):
   - **Organization**: registered company, needs a D-U-N-S number whose name and address
     match the Play Console profile exactly. No closed-testing gate before production. Best
     for clients, agencies' own products and any finance or health app.
   - **Personal**: an individual. Accounts created after November 2023 must run a closed test
     (currently at least 12 testers opted in for 14 continuous days) before they can apply for
     production access. Budget about three weeks for this.
   Explain the trade-off in two or three sentences, then the cost (one-time registration fee).
3. **D-U-N-S, if organization.** Check whether the company already has a number (Dun &
   Bradstreet lookup). If not, request one early: it can take days to weeks. In Bangladesh it
   is issued through the local Dun & Bradstreet partner. The legal name and address must match
   what is entered in Play Console, character for character where possible.
4. **Verification checklist.** Legal name and address, a contact email and phone that will be
   verified, a public developer email, a website for organizations, and (personal accounts) a
   physical Android device signed in to the Play Console app. Use a role mailbox
   (for example `android@company.example`) instead of one employee's Gmail.
5. **Client work.** Recommend the client-owned pattern in
   [references/client-apps-and-transfer.md](references/client-apps-and-transfer.md): the client
   creates and pays for the account, then invites the developer under *Users and permissions*
   with only the permissions needed. Never ask for the client's Google password.
6. **Transfers.** If the app already lives in the wrong account, follow the transfer checklist
   in the same reference: both accounts in good standing, linked services (Firebase, AdMob,
   Google Cloud, Play Games, merchant/payments profile) moved or re-linked separately, and
   subscribers informed if the seller name changes.
7. **Summarise** as a short plan with owner, account type, cost, documents, expected wait, and
   the date by which each step must be done to hit the launch date.

## Output

```text
Recommendation: organization account owned by Client Ltd (finance-related app, client must own it)
Needed: D-U-N-S for "Client Ltd", same address as trade licence; role email android@client.example
Developer access: invite dev@agency.example under Users and permissions (release manager, no financial data)
No closed-test gate for organization accounts; still run internal + closed testing for quality.
Timeline: D-U-N-S request today -> account verification (allow 1-2 weeks) -> first release.
Check current rules in the Play Console Help Center before paying the fee.
```
