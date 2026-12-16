# Submitting for review — release options and the API

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

**Read this warning before using any endpoint below.** Exactly one App Store Connect API path was
confirmed against an Apple page during research: `POST /v1/buildUploads` `[verified: the
upload-builds help page]`. Every other path, field, and enum value on this page is `[unverified]` —
recalled, not read. Resolve each one with §4 before calling it. An agent that hardcodes an
unverified path here will produce a confident-looking 404.

---

## 1. Release options

Three decisions, all set on the version before or at submission.

| Option | Meaning | Confidence |
|---|---|---|
| **Manual release** | Approved version waits; you press Release | `[unverified]` as a field name; the behaviour is standard |
| **Automatic release** | Goes live as soon as it is approved | same |
| **Scheduled release** | Goes live on a date you set, once approved | same |
| **Phased release** | Staged rollout of an *update* to existing users over roughly a week, pausable | mechanism `[unverified]`, schedule `[unverified]` |

Things to be careful about:

- Phased release applies to **updates for existing users**. New users downloading from the store get
  the new version immediately regardless `[unverified]`.
- The specific percentage curve people quote (1 / 2 / 5 / 10 / 20 / 50 / 100 over seven days) is
  `[unverified]`. Do not promise a customer a specific day-3 percentage; say "a staged rollout over
  about a week" and read the actual state in App Store Connect.
- Phased release can be paused and can be completed early (release to everyone) `[unverified]`.
- How phased release interacts with manual release is `[unverified]`. Verify in App Store Connect
  for the specific app before designing a rollout plan around it.

In fastlane, `automatic_release: false` is used widely; `phased_release: true` is `[unverified]` as
an option name — run `fastlane action upload_to_app_store` to confirm before scripting it.

---

## 2. Version release notes

- **What's New is required for version updates** `[verified]`.
- Generic text ("bug fixes and performance improvements") is acceptable **only** for a pure
  bug-fix / security / performance release. On a feature release it is a **guideline 2.3.12**
  rejection `[verified]`.
- The commonly cited 4,000-character limit for What's New is `[snippet]` — Apple publishes no
  character limit for it. Only **App Review Notes** has an Apple-published cap, and it is
  **4000 bytes**, not characters `[verified]`.

---

## 3. Submission assembly

App Store Connect groups a version and its in-app purchases into a single **review submission**.

- A **first-ever IAP must be attached to the same review submission as the app version.** Submitting
  the version alone while products sit unattached produces a 2.1(b) App Completeness rejection
  `[unverified as a mechanism; guideline 2.1 itself is verified]`.
- Confirm the products are inside the version's submission *before* sealing it. Once a version is in
  review, attaching more items to that submission is not possible through the UI.
- An approved version whose IAPs were not approved ships a paywall that cannot load products. Hold
  a manual release until both are through.

---

## 4. Resolving an endpoint before you call it

`developer.apple.com/documentation/` pages are client-rendered single-page apps: a plain fetch
returns only a `<title>`. The readable content lives at a JSON endpoint `[verified as a technique]`:

```
https://developer.apple.com/tutorials/data/documentation/<path>.json
```

So, to confirm a review-submission endpoint actually exists and get its real request body:

```bash
curl -s https://developer.apple.com/tutorials/data/documentation/appstoreconnectapi.json \
  | python3 -m json.tool | less

# then walk down into the section you need, e.g.
curl -s https://developer.apple.com/tutorials/data/documentation/appstoreconnectapi/reviewsubmissions.json \
  | python3 -m json.tool
```

The path segment after `documentation/` is the same slug as the human-facing URL, lowercased. A 404
from the JSON endpoint means the slug is wrong, **not** necessarily that the endpoint does not
exist — check the parent page's topic list rather than guessing sibling slugs.

Apple also publishes a downloadable OpenAPI specification for the App Store Connect API from within
App Store Connect itself `[unverified]`. If you can get it, it beats every method above: it is
machine-readable, complete, and versioned.

---

## 5. The endpoints, with confidence

| Step | Endpoint | Confidence |
|---|---|---|
| Upload a build | `POST /v1/buildUploads` | `[verified]` |
| List versions for an app | `GET /v1/apps/{id}/appStoreVersions` | `[unverified]` |
| Create a review submission | `POST /v1/reviewSubmissions` | `[unverified]` |
| Attach the version to it | `POST /v1/reviewSubmissionItems` | `[unverified]` |
| Submit it | `PATCH /v1/reviewSubmissions/{id}` with `submitted: true` | `[unverified]` |
| Release an approved version now | `POST /v1/appStoreVersionReleaseRequests` | `[unverified]` |
| Read/drive phased release | `GET`/`PATCH /v1/appStoreVersionPhasedReleases/{id}` | `[unverified]` |
| Set App Review contact/notes | `PATCH /v1/appStoreReviewDetails/{id}` | `[unverified]` |

Base URL `https://api.appstoreconnect.apple.com` `[unverified]`.

---

## 6. Authentication

The API uses a JWT signed **ES256** with the `.p8` private key `[unverified as documented here —
confirm against the JSON endpoint above before shipping this in a pipeline]`.

```python
# pip install pyjwt cryptography
import time, jwt   # [unverified] — claim names and audience recalled, not read from Apple

KEY_ID    = "ABC1234567"
ISSUER_ID = "6053b7fe-68a8-4acb-89be-165aa6465141"
PRIVATE   = open("AuthKey_ABC1234567.p8").read()

token = jwt.encode(
    {
        "iss": ISSUER_ID,
        "iat": int(time.time()),
        "exp": int(time.time()) + 1200,      # 20 minutes is the documented maximum for fastlane
        "aud": "appstoreconnect-v1",
    },
    PRIVATE,
    algorithm="ES256",
    headers={"kid": KEY_ID, "typ": "JWT"},
)
print(token)
```

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://api.appstoreconnect.apple.com/v1/apps?filter[bundleId]=com.example.myapp" \
  | python3 -m json.tool
```

**Run that `GET /v1/apps` call first.** It is the cheapest way to prove the token, the key scope,
and the base URL all work before you attempt a state-changing call. If it returns your app, the
authentication half of the problem is solved and any later failure is about the endpoint, not the
key.

The 1200-second maximum token lifetime is `[verified]` in fastlane's API-key documentation, which is
strong evidence Apple enforces it; Apple's own statement of it was not read this session.

---

## 7. When fastlane is available, use fastlane

Every endpoint above is `[unverified]`. `upload_to_app_store(submit_for_review: true)` is not — it
is fastlane's documented path and fastlane tracks Apple's API changes for you. Hand-rolling the
review submission is worth it only when there is no Ruby toolchain, or when you need something
deliver does not expose. If you do hand-roll it, resolve every path with §4 first and record what
you resolved, with the date, next to the code.
