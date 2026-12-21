1. **Add the BrowserStack Node SDK, pinned exactly** to the current release (`npm view
   browserstack-node-sdk version`), and keep the user's Playwright version; this changes `package.json`:
   ```bash
   npm i -D -E browserstack-node-sdk@<current>
   ```
2. **Only if the SDK can't run their Playwright version** (it fails before any session with
   `configLoader.js doesn't exist`, or BrowserStack rejects the client version): first update the
   SDK; if that doesn't fix it, propose pinning `@playwright/test` and `playwright` to `1.64.1`
   (tested with the SDK on desktop, Android and iPhone) with `npm i -D -E`. Never
   downgrade further.
3. **`webServer` or localhost targets:** set `browserstackLocal: true` in `browserstack.yml` and say
   so in the plan; the SDK starts the tunnel.
4. **Desktop macOS rows use `playwright-webkit`, never `Safari`.** On desktop, Playwright on
   BrowserStack accepts only `chrome`, `edge`, `playwright-chromium`, `playwright-webkit` or
   `playwright-firefox`: a `browserName: Safari` on an `os: OS X` row fails every test on that platform with `Invalid 'browser'`. If the
   project's `browserstack.yml` has one, change it to `playwright-webkit` with `browserVersion: latest`
   (a Safari version such as `15.6` is not a WebKit version) and show the diff. Keep
   `safari` only on real iPhone rows (`deviceName: iPhone …`).
