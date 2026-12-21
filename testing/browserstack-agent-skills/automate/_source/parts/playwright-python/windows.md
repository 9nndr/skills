**Python on Windows:** create the environment with `python -m venv .venv` (or `py -3 -m venv .venv`;
`python3` there may open the Microsoft Store instead), and use `.venv\Scripts\pip`,
`.venv\Scripts\python` and `.venv\Scripts\browserstack-sdk` wherever this skill says `.venv/bin/…`
(with `.venv-browserstack` or the other folder B2 chose, if not `.venv`).
The sample's macOS row swap (A4):
`$f = (Resolve-Path browserstack.yml).Path; [IO.File]::WriteAllText($f, ([IO.File]::ReadAllText($f) -replace 'osVersion: Ventura', 'osVersion: Sequoia'))`.
Find a desktop Safari row: `Select-String -Path browserstack.yml -Pattern "browserName: *safari" -Context 3,0`.
The iPhone build (the last command clears the setting, so later runs use `browserstack.yml` again):
`$env:BROWSERSTACK_CONFIG_FILE = "browserstack-ios.yml"; .venv\Scripts\browserstack-sdk pytest; Remove-Item Env:BROWSERSTACK_CONFIG_FILE`.
