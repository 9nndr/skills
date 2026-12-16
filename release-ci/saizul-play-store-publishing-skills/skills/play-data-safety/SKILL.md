---
name: play-data-safety
description: Fill in the Google Play Data safety form correctly and meet the related policies - map the app's SDKs (Firebase, AdMob, Meta, analytics, crash reporting, payments, push) and permissions to Data safety data types, collected vs shared, purposes, encryption in transit and deletion, with a script that scans an Android or Flutter project (Gradle, pubspec.yaml, AndroidManifest.xml); write or check the privacy policy; and implement the account deletion requirement (in-app path plus a web link). Use when the user asks about the Data safety section, a Data safety or User Data policy rejection, the privacy policy URL, "account deletion" requirement, what data Firebase or AdMob collects, or before the first production release. Not legal advice; not affiliated with Google.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only; scans the project folder you give it.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play Data safety, privacy policy and account deletion

Play compares what the Data safety form says with what the app and its SDKs actually do. A
mismatch is one of the most common rejections. This skill builds the answers from the code, then
checks the privacy policy and account deletion requirements that go with them.

Not legal advice. The developer is responsible for the declarations; for regulated data (health,
finance, children) recommend a privacy professional.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Help me fill the Data safety form", "what does Firebase / AdMob collect?"
- "Rejected: Data safety section does not match", "User Data policy" emails
- "Do I need account deletion?", "write a privacy policy for my app"

## When not to use

- Permission declaration forms (SMS, background location, all files access): `play-permission-declarations`
- Listing text: `play-store-listing-aso`

## Workflow

1. **Scan the project.**
   ```bash
   python3 scripts/data_safety_map.py path/to/project
   python3 scripts/data_safety_map.py path/to/project --json
   ```
   For release builds also check the merged manifest
   (`app/build/intermediates/merged_manifests/release/AndroidManifest.xml`) because libraries add
   permissions. Exit code 1 means there are gaps to resolve.
2. **Interview the user** about what the app itself sends to its own server: account data,
   user content, payments, location, contacts, messages. The script only sees SDKs and permissions.
3. **Build the answers** with [references/data-safety-guide.md](references/data-safety-guide.md):
   for each data type, collected and/or shared, ephemeral or not, required or optional, and
   purposes. Data processed only on device is not "collected". Transfers to a service provider
   that processes data on your behalf are usually not "sharing".
4. **Security section.** Encrypted in transit (HTTPS everywhere, no cleartext), whether users can
   request deletion, and independent security review only if one was done.
5. **Account deletion.** If users can create an account, they must be able to delete it inside
   the app and request deletion from a web page without reinstalling. Check the code (the script
   looks for deletion code), and draft the web page text using the guide. Deleting the account
   must delete or anonymise associated data, except what law requires you to keep (say which and
   for how long).
6. **Privacy policy.** Check the URL is public, not a PDF or a login page, names the developer as
   on Play, lists the same data types and purposes as the form, covers retention and deletion, and
   gives a contact. Use the outline in the guide if the user has none.
7. **Deliver** a table the user can copy into Play Console, the list of gaps, and the policy or
   deletion-page drafts. The user submits the form themselves.

## Output

```text
| Data type | Collected / shared | Purposes | From |
| Device or other IDs | collected and shared | Advertising or marketing, Analytics | Google AdMob, Firebase |
| Email address | collected | Account management | Sign-in (Firebase Auth) |
Security: encrypted in transit yes; deletion request yes (in app: Settings > Delete account; web: https://example.com/delete-account)
Gaps: privacy policy does not mention AdMob; add the advertising ID section.
```
