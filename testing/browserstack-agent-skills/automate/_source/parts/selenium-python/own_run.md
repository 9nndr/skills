- **pytest:** `.venv/bin/browserstack-sdk pytest <tests>` (never bare `pytest`).
- **unittest:** run the suite through pytest, which runs `unittest.TestCase` classes unchanged:
  `.venv/bin/browserstack-sdk pytest -o "python_files=test*.py" <tests>`. The `-o` option makes
  pytest pick up the same files as unittest's discovery (`test*.py`); on its own pytest looks only at
  `test_*.py` and `*_test.py`. If the project discovers tests with its own pattern (`-p`), use that
  pattern instead. pytest doesn't use a `load_tests` function: if the suite has one, compare the
  number of tests pytest collects with the number unittest runs, and tell the user if they differ.
  Never `browserstack-sdk python -m unittest`: run that
  way, test results don't reach BrowserStack, so the dashboard and the exit code can't be trusted.
- **behave:** `.venv/bin/browserstack-sdk behave`.
- **Robot Framework:** `( . .venv/bin/activate && browserstack-sdk robot <tests dir> )`. The SDK runs
  Robot through pabot and starts `browserstack-sdk` again from `PATH`, so the virtual environment
  must be active and `robotframework-pabot` installed: without them it exits 0 with no tests and no
  build. With failing tests it exits with the number of failures, after an `Exception ignored in
  atexit callback … SystemExit: <n>` traceback: that traceback is harmless. For a Robot run, the
  SDK's logs are in `pabot_results/<n>/` rather than `log/`: read those when a run fails.
- **Plain script:** `.venv/bin/browserstack-sdk python <script>.py`.

These lines also appear on genuine BrowserStack runs and are harmless: `[SDKCLI][ERROR] - Failed
to patch pytest selenium … No module named 'pytest_selenium'`, `failed to setup playwright: No
module named 'playwright'`, "Please install pytest-selenium package", and Selenium's
`DeprecationWarning: setting remote_server_addr …`, SeleniumManager's warning about a
`chromedriver` in `PATH`, and "Build is CLI-managed … skipping stop API request". Don't install
packages to silence them.
