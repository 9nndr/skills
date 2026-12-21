| Task | Command |
| --- | --- |
| Sample build | `git clone -b main https://github.com/browserstack/python-selenium-browserstack.git && cd python-selenium-browserstack && python3 -m venv .venv && .venv/bin/pip install --no-cache-dir -r requirements.txt && .venv/bin/browserstack-sdk python ./tests/test.py` |
| Your tests (pytest) | `.venv/bin/browserstack-sdk pytest tests/` |
| Your tests (unittest) | `.venv/bin/browserstack-sdk pytest -o "python_files=test*.py" tests/` |
| Your tests (behave) | `.venv/bin/browserstack-sdk behave` |
| Your tests (Robot) | `( . .venv/bin/activate && browserstack-sdk robot tests/ )` with `robotframework-pabot` installed |
| Install the current SDK | `.venv/bin/pip install --no-cache-dir https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz` |
| SDK version installed | `.venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"` |
| Docs | https://www.browserstack.com/docs/automate/selenium/getting-started/python |
