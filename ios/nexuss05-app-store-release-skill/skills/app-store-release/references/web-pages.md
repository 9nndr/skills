# Support, privacy and marketing pages

ASC requires a **Support URL** and a **Privacy Policy URL**. A **Marketing URL** is optional.

## 1. Generate them

Make one self-contained HTML file per page, with **all languages in the same file**:
- **support.html:**
  - one-paragraph intro;
  - FAQ as `<details>/<summary>`: setup, pairing/sign-in, common errors and fixes, notifications, how to delete data or unpair, languages;
  - a "Contact us" card with the support email ("include your iPhone model, iOS version and a short description").
- **privacy.html.** Effective date, then:
  1. who is responsible (developer name, country, email);
  2. what the developer collects. Be truthful: if there are no analytics/SDKs/accounts, say "nothing";
  3. where user content lives (e.g. the user's own iCloud via CloudKit) and how long;
  4. on-device data;
  5. each permission and why;
  6. statistics Apple provides to developers (aggregated, opt-in);
  7. how to delete everything;
  8. children;
  9. user rights: GDPR for EU users, including the right to complain to the local data-protection authority;
  10. changes to the policy.

  This mirrors what the App Privacy questionnaire says ("Data Not Collected" only if true). It is a template, not legal advice: ask the user to review it.
- **index.html (marketing):**
  - hero image (the Store header);
  - subtitle + promotional text;
  - the Store description rendered as cards;
  - a screenshot gallery;
  - a "Download on the App Store" text button to `https://apps.apple.com/app/id<appId>`.

    Don't use Apple's badge artwork unless you follow Apple's marketing guidelines.

Structure that works well:
```html
<nav class="langs"><a href="#en">English</a><a href="#it">Italiano</a>…</nav>
<section class="lang" id="en" lang="en">…</section>
<section class="lang" id="it" lang="it">…</section>
<style>
@supports selector(:has(*)){
  .lang{display:none} #en{display:block}
  .lang:target,.lang:has(:target){display:block}
  body:has(.lang:not(#en):target) #en{display:none}
}
</style>
<script>/* no hash → pick the first browser language that has a section */
(function(){if(location.hash)return;for(const l of navigator.languages||[]){const c=l.toLowerCase(),t=c.startsWith('zh-hant')||/zh-(tw|hk|mo)/.test(c)?'zh-hant':c.startsWith('zh')?'zh-hans':c.startsWith('pt')?'pt-br':c.split('-')[0];
if(document.getElementById(t)){if(t!=='en')location.replace('#'+t);break}}})();</script>
```
- Link straight to a language with `support.html#fr`, and use that per locale in ASC.
- Mobile-first, no external dependencies, images in `img/` (JPEG ~1600 px wide is plenty).
- Add `<meta name="apple-itunes-app" content="app-id=<appId>">` to the marketing page for Safari's smart banner.

## 2. Host them

Layout of the published folder:
```
site/
  index.html      ← marketing (optional)
  support.html
  privacy.html
  img/…
```
Pick one host:

**GitHub Pages (free, simplest)**
1. Put `site/` in a public repo, e.g. `<app>-site`. On free plans the repo must be public.
   ```bash
   cd site && git init -b main && git add . && git commit -m "Support and privacy pages"
   gh repo create <user>/<app>-site --public --source=. --push
   gh api -X POST repos/<user>/<app>-site/pages -f "source[branch]=main" -f "source[path]=/"
   ```
2. After ~1 minute the pages are at `https://<user>.github.io/<app>-site/support.html` (and `/privacy.html`, `/`).
3. Optional custom domain:
   - add a `CNAME` file with `app.example.com`;
   - create a DNS CNAME record pointing to `<user>.github.io`;
   - enable "Enforce HTTPS" in the repo's Pages settings.

**Vercel (free hobby plan, instant deploys)**
1. `npm i -g vercel`, then inside `site/`: `vercel` (first time: log in and accept the defaults; there is no build step, so the output directory is `.`).
2. `vercel --prod` publishes to `https://<project>.vercel.app/support.html`.
3. Or connect the GitHub repo in the Vercel dashboard so every push redeploys.
4. Custom domain: Project → Settings → Domains.

**Own website.** Upload `site/` into a folder (e.g. `https://example.com/<app>/`) over FTP or the host's file manager.

## 3. Verify before pasting the URLs into ASC
```bash
for p in support.html privacy.html index.html; do curl -s -o /dev/null -w "$p %{http_code}\n" "https://<host>/<path>/$p"; done
```
- All must return `200` over **https**.
- Compare checksums with the local files to be sure the latest version is live.
- Then set Support URL (every version locale) and Privacy Policy URL (every app-info locale) in ASC.
