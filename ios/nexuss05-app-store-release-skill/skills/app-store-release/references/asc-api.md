# App Store Connect through its web API

Fast, scriptable and verifiable alternative to clicking through ASC. It works the same for every platform (iOS, macOS, tvOS, visionOS, watchOS): each platform has its own `appStoreVersions` with `platform` = `IOS`, `MAC_OS`, `TV_OS`, `VISION_OS`. watchOS lives inside the iOS version.

Run `fetch` inside an ASC tab with any browser tool that can execute JavaScript in the page (e.g. Claude in Chrome, a Playwright/Chrome DevTools MCP, or the browser console). The page's session cookies authenticate it.
- Writes need the header `X-Csrf-Itc: [asc-ui]`.
- Keep each script call short (~40 s). For long waits, loop a few 10–12 s sleeps per call.
- This is the private API the ASC web app itself uses. It can change; if a call 404s, fall back to the UI.

```js
const H = {'Content-Type':'application/json','X-Csrf-Itc':'[asc-ui]'};
const get = async u => (await fetch(u,{credentials:'include',cache:'no-store'})).json();
const patch = (type,id,attributes) => fetch(`/iris/v1/${type}/${id}`,{method:'PATCH',credentials:'include',headers:H,
  body:JSON.stringify({data:{type,id,attributes}})});
```

| What | Read | Write (PATCH unless noted) |
|---|---|---|
| Name, subtitle, privacy URL per locale | `/iris/v1/apps/<appId>/appInfos?include=appInfoLocalizations&limit[appInfoLocalizations]=50` | `appInfoLocalizations/<id>` {name, subtitle, privacyPolicyUrl} |
| Description, keywords, promo text, support/marketing URL | `/iris/v1/apps/<appId>/appStoreVersions?include=appStoreVersionLocalizations&limit[appStoreVersionLocalizations]=50` | `appStoreVersionLocalizations/<id>` {description, keywords, promotionalText, supportUrl, marketingUrl} |
| Copyright, release type | version above | `appStoreVersions/<id>` {copyright, releaseType} |
| Attach a build | `/iris/v1/builds?filter[app]=<appId>&filter[version]=<n>` | PATCH `appStoreVersions/<vid>/relationships/build` body `{data:{type:'builds',id}}` → 204 |
| Upload processing | `/iris/v1/apps/<appId>/buildUploads?limit=3` (PROCESSING → COMPLETE) | — |
| Review info | `appStoreVersions/<vid>/appStoreReviewDetail` | `appStoreReviewDetails/<id>` {notes, demoAccountRequired, contact…}. If none exists, POST `appStoreReviewDetails` with relationship `appStoreVersion` |
| Review attachments | `appStoreReviewDetails/<id>/appStoreReviewAttachments` (assetDeliveryState COMPLETE) | use the page's file input (below) |
| App Privacy published? | `/iris/v1/apps/<appId>/dataUsagePublishState` | in the UI |
| Current price set? | `/iris/v1/apps/<appId>/appPriceSchedule?include=manualPrices,baseTerritory`: needs at least one manual price for the base territory | in the UI: Pricing and Availability → App price |
| Availability set? | `/iris/v1/apps/<appId>/appAvailabilityV2?include=territoryAvailabilities&limit[territoryAvailabilities]=200`: count entries with `available: true` | in the UI: Pricing and Availability → App availability |

For price and availability, empty data or a 404 usually means "never set", but can also mean the endpoint changed. Open the Pricing and Availability page to tell which before reporting it.

## Lessons learned
- **Name uniqueness false alarms.** Saving several locales at once with the same name can return "app name … already being used". Save the primary locale first, then PATCH each other locale **one at a time**.
  - A name truly taken by another developer fails even alone.
  - Published apps show up in `https://itunes.apple.com/search?term=<name>&entity=software&country=us`. Names merely reserved don't.
- **Edit text in place.** To change existing descriptions, edit the live ASC text in a script rather than overwriting it with a local copy (the user may have edited it by hand).
  - Match **exact lines**, not keywords: a keyword filter can delete a sentence you meant to keep.
  - Afterwards compare a hash (SHA-256) of online vs local text for every locale.
- **CSP blocks fetching local files** from ASC pages. To bring a large local JSON into the page, inject a hidden `<input type=file>` and fill it with the browser tool's file-upload action, then read it with FileReader.
- **Uploads (screenshots, review video):** locate the page's real file input and use the browser tool's file-upload action. Clicking it opens a native picker you can't drive.
  - Browser tools often cap uploads (e.g. 10 MB), so convert videos first:
    ```bash
    ffmpeg -i in.MOV -map 0:v:0 -map '0:a:0?' -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out.mp4
    ```
    Quote `'0:a:0?'` in zsh.
- **Stale tabs.** Old ASC tabs with failed edits keep "unsaved changes". Ask the user to discard them so they can't overwrite good data.

## Official alternatives (CI, no browser)

- **App Store Connect API**, the public one at `https://api.appstoreconnect.apple.com/v1/...`, with the same resource names as above.
  - Create a key in ASC → Users and Access → Integrations → App Store Connect API. Download the `.p8` **once** and note the Key ID and Issuer ID.
  - Sign a short-lived ES256 JWT (`aud: appstoreconnect-v1`, max 20 min).
  - Treat the `.p8` as a secret: never commit it.
- **Upload from the CLI:** `xcrun altool --upload-package <file.ipa|.pkg> --type ios|macos|appletvos|visionos --apiKey <KEY_ID> --apiIssuer <ISSUER_ID>`, or Transporter.app.
- **fastlane:**
  - `deliver` pushes metadata and screenshots from folders;
  - `pilot` handles TestFlight;
  - `match` and `gym` handle signing and builds.

  Good once a project has CI. Overkill for a first release.
