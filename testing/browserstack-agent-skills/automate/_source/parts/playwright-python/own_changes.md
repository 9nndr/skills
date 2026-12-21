1. **A virtual environment for the BrowserStack run** (a new folder `.venv`; if the project already
   has a `.venv`, use `.venv-browserstack`, or a new name if that one also exists and has `selenium`
   installed; adapt the commands, and don't install into the user's own environment) without the user's Selenium packages: their `playwright` and runner versions
   plus the current BrowserStack SDK from BrowserStack's server, which has the current release:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install --no-cache-dir "playwright==<their version>" <runner packages> \
     https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz
   .venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"
   ```
   `<runner packages>`, at the user's versions: pytest → `"pytest==<v>" "pytest-playwright==<v>"`;
   behave → `"behave==<v>"`; plain scripts → nothing more. If the install fails because a pinned
   package doesn't support this Python (`Requires-Python`), keep the user's pins: offer to build
   `.venv` with another Python already installed (for example `python3.12 -m venv .venv`), or tell
   the user which Python to install.
   If git doesn't ignore the virtual environment folder yet, add it to `.gitignore` in the same
   diff as `log/`.
2. **Pin the SDK by URL in `requirements.txt`** (diff), so the next install gets the same version:
   ```
   browserstack-sdk @ https://sdk-assets.browserstack.com/python/browserstack_sdk-<version>.tar.gz
   ```
   The plan can show this line with `<version>` until the install reveals it. If `requirements.txt`
   also lists `selenium`, say in the report that a full `pip install -r requirements.txt`
   brings the clash back, and offer a lasting fix: a separate `requirements-browserstack.txt`
   with only this stack.
3. **Write `browserstack.yml` from the file below** rather than with `browserstack-sdk setup`, so the
   credentials stay in environment variables only. Use it with `framework` set to the runner (`pytest` or `behave`).
4. **Desktop macOS rows use `playwright-webkit`, never `Safari`.** On desktop, Playwright on
   BrowserStack accepts only `chrome`, `edge`, `playwright-chromium`, `playwright-webkit` or
   `playwright-firefox`: a `browserName: Safari` on an `os: OS X` row fails every test on that platform with `Invalid 'browser'`. If the
   project's `browserstack.yml` has one, change it to `playwright-webkit` with `browserVersion: latest`
   (a Safari version such as `15.6` is not a WebKit version) and show the diff. Keep
   `safari` only on real iPhone rows (`deviceName: iPhone …`).
