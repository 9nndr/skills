```bash
python3 -m venv .venv
.venv/bin/pip install --no-cache-dir -r requirements.txt   # --no-cache-dir: fetch the current SDK, not an older cached copy
.venv/bin/browserstack-sdk python ./tests/test.py
```

On Windows, see **On Windows**. The SDK runs
`tests/test.py` (adds a product to the cart on bstackdemo.com and checks it is there) on every
platform in `browserstack.yml`, in parallel, and the test reports its own pass/fail to BrowserStack.
The run prints little. These are harmless, and the API check shows the real result: `TestClient:
Failed to set session name` / `Failed to mark session status: 'sessionId'`, a Test Observability
"not supported" message, a "Set testReporting: true" banner, and a SeleniumManager warning about
a chromedriver already in PATH.
