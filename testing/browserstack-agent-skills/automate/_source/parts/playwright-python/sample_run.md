The sample leaves Playwright unpinned. Install it pinned to 1.64.1, the newest Playwright this skill
was checked with: the SDK hooks into Playwright's internals, which changed in Playwright 1.65.
`--no-cache-dir` makes pip fetch the current SDK instead of reusing an older cached copy:

```bash
python3 -m venv .venv
.venv/bin/pip install --no-cache-dir -r requirements.txt "playwright==1.64.1"
.venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"
sed -i.bak "s/osVersion: Ventura/osVersion: Sequoia/" browserstack.yml && rm -f browserstack.yml.bak
.venv/bin/browserstack-sdk pytest -s tests/sample-test.py
```

The `sed` line moves the sample's macOS row (its WebKit row) from Ventura to Sequoia: on Ventura WebKit the
sample's `to_have_count` check fails every run. List the Playwright pin, this swap and
the A3 changes in the plan. On Windows, see **On Windows**. The SDK
runs `tests/sample-test.py` (adds a product to the cart on bstackdemo.com and checks the cart) on
every platform in `browserstack.yml` (desktop Chrome, WebKit and Firefox), in parallel, and the
test reports its own pass/fail. The browsers run on BrowserStack, so don't run `playwright install`. The SDK's notices "Please
install pytest-selenium package", "Failed to patch pytest selenium" and "playwright.Android not
importable" are harmless; don't install packages to silence them.

When you read the sample's `browserstack.yml` for the plan, look for a `browserName: Safari` on a
desktop (`os:`) row. If there is one, list the change to `playwright-webkit` with
`browserVersion: latest` in the plan, and make it after cloning, before running (find it with
`grep -niB3 "browserName: *safari" browserstack.yml`); `safari` stays only on real iPhone rows.
