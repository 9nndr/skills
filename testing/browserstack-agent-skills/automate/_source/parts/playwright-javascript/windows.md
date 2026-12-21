**Node on Windows:** npm and npx run as written. If PowerShell refuses `npm.ps1` or `npx.ps1`
("running scripts is disabled"), call `npm.cmd` and `npx.cmd` instead; don't change the execution
policy. The sample's locator fix (A4):
`$f = (Resolve-Path tests\bstack_test_demo.js).Path; $t = [IO.File]::ReadAllText($f); if ($t.Contains("{ name: 'Dropdown' }")) { [IO.File]::WriteAllText($f, $t.Replace("{ name: 'Dropdown' }", "{ name: 'Dropdown', exact: true }")) }; git diff tests/`.
Find a desktop Safari row: `Select-String -Path browserstack.yml -Pattern "browserName: *safari" -Context 3,0`.
