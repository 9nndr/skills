| Logs show `unpatched method: new_page/launch/connect`; a browser opens locally | The SDK patched Playwright instead of Selenium: use a virtual environment without `playwright`/`pytest-playwright` (B2, step 1) |
| Old SDK behaviour, or `pip` installs `browserstack-sdk` 1.51.x | Install the current SDK from `https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz` |
| `browserstack-sdk: command not found` | Use the virtual environment's copy: `.venv/bin/browserstack-sdk` |
| unittest run with `python -m unittest`: sessions show `passed` although tests failed | Run the suite through `browserstack-sdk pytest` (B3), so each test's result reaches BrowserStack |
| unittest suite run through pytest: no tests collected, or fewer than unittest finds | Add `-o "python_files=test*.py"` (or the project's own `-p` pattern), as in B3 |
| Robot: the run ends at once with exit 0, no tests and no build | `robotframework-pabot` is missing or the virtual environment isn't active: install it and run as in B3 |
| Android: `Unable to maximize window` | `maximize_window()` on a real phone: guard it as in B2, step 5 |
