1. **A virtual environment with only the Selenium stack** (a new folder `.venv`; if the project
   already has a `.venv`, use `.venv-browserstack`, or a new name if that one also exists and has
   `playwright` installed; adapt the commands, and don't install into the user's own environment): the user's own `selenium` and runner versions plus the current
   BrowserStack SDK from BrowserStack's server, which has the current release:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install --no-cache-dir "selenium==<their version>" <runner packages> \
     https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz
   .venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"
   ```
   `<runner packages>`, at the user's versions where they pin them: pytest → `"pytest==<v>"`;
   unittest → `pytest` too (B3 runs unittest suites through pytest); behave → `"behave==<v>"`;
   Robot → `"robotframework==<v>" "robotframework-seleniumlibrary==<v>" robotframework-pabot`;
   plain scripts → nothing more. Leave out `"selenium==<their version>"` if the project doesn't pin
   selenium (Robot projects usually get it through SeleniumLibrary). If the install fails because a
   pinned package doesn't support this Python (`Requires-Python`), keep the user's pins: offer to
   build `.venv` with another Python already installed (for example `python3.12 -m venv .venv`),
   or tell the user which Python to install.
   If git doesn't ignore the virtual environment folder yet, add it to `.gitignore` in the same
   diff as `log/`.
2. **Pin the SDK by URL in `requirements.txt`** (diff), so the next install gets the same version:
   ```
   browserstack-sdk @ https://sdk-assets.browserstack.com/python/browserstack_sdk-<version>.tar.gz
   ```
   The plan can show this line with `<version>` until the install reveals it. If `requirements.txt`
   also lists `playwright` or `pytest-playwright`, say in the report that a full `pip install -r requirements.txt`
   brings the clash back, and offer a lasting fix: a separate `requirements-browserstack.txt`
   with only this stack. For Robot, add `robotframework-pabot` to `requirements.txt` in the same
   diff: without it a fresh install runs no tests (B3).
3. **Write `browserstack.yml` from the file below** rather than with `browserstack-sdk setup`, so the
   credentials stay in environment variables only.
4. **Robot only:** also add `/pabot_results/` (it holds SDK logs), `/output.xml`, `/log.html`,
   `/report.html`, `/.pabotsuitenames` (the run writes these at the project root) and
   `*-screenshot-*.png` (SeleniumLibrary's failure screenshots) to `.gitignore` in the same diff,
   right after adding `log/`:
   ```bash
   [ -n "$(tail -c1 .gitignore 2>/dev/null)" ] && echo >> .gitignore
   for p in /pabot_results/ /output.xml /log.html /report.html /.pabotsuitenames '*-screenshot-*.png'; do grep -qxF "$p" .gitignore 2>/dev/null || echo "$p" >> .gitignore; done
   ```
5. **`maximize_window()` on real phones** (only if the plan includes phones): run it on desktop only:
   ```python
   if str(driver.capabilities.get("platformName", "")).lower() not in ("android", "ios"):
       driver.maximize_window()
   ```
