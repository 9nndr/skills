$python = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue |
    Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' } |
    Select-Object -First 1
$pythonArgs = @()
if (-not $python) {
    $python = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    $pythonArgs = @('-3')
}
if (-not $python) {
    [Console]::Error.WriteLine('Python 3.11+ is required. Install Python and add it to PATH.')
    exit 1
}
& $python.Source @pythonArgs -c 'import sys; sys.exit(sys.version_info < (3, 11))'
if ($LASTEXITCODE -ne 0) {
    [Console]::Error.WriteLine('A working Python 3.11+ interpreter is required.')
    exit 1
}
# ProcessStartInfo takes a Windows command line. Encode each token using
# the CRT rules, including backslashes before a quote or the closing quote.
$tokens = $pythonArgs + @('-B', "$PSScriptRoot/deploy.py") + @($args)
$quoted = foreach ($token in $tokens) {
    $escaped = ([string]$token) -replace '(\\*)"', '$1$1\"'
    '"' + ($escaped -replace '(\\+)$', '$1$1') + '"'
}
$start = New-Object System.Diagnostics.ProcessStartInfo
$start.FileName = $python.Source
$start.Arguments = $quoted -join ' '
$start.UseShellExecute = $false
$start.WorkingDirectory = (Get-Location -PSProvider FileSystem).ProviderPath
$process = [System.Diagnostics.Process]::Start($start)
try {
    $process.WaitForExit()
    exit $process.ExitCode
} finally {
    $process.Dispose()
}
