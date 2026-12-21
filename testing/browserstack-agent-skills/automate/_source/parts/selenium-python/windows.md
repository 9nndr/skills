**Python on Windows:** create the environment with `python -m venv .venv` (or `py -3 -m venv .venv`;
`python3` there may open the Microsoft Store instead), and use `.venv\Scripts\pip`,
`.venv\Scripts\python` and `.venv\Scripts\browserstack-sdk` wherever this skill says `.venv/bin/…`
(with `.venv-browserstack` or the other folder B2 chose, if not `.venv`).
For Robot, put the environment on `PATH` for the run instead of activating it (an activation script
can be blocked by the execution policy; don't change the policy):
`$env:PATH = "$PWD\.venv\Scripts;$env:PATH"; browserstack-sdk robot <tests dir>`.
The Robot `.gitignore` entries in PowerShell (it first ends an unfinished last line, then adds each
entry that isn't already a whole line):
`$g = '.gitignore'; if ((Test-Path $g) -and ((Get-Content -Raw $g) -match '[^\n]\z')) { Add-Content -Path $g -Value '' }; foreach ($p in '/pabot_results/','/output.xml','/log.html','/report.html','/.pabotsuitenames','*-screenshot-*.png') { if (-not (Test-Path $g) -or -not ((Get-Content $g) -contains $p)) { Add-Content -Path $g -Value $p } }`.
