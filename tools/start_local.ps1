$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = (Join-Path $repoRoot 'backend') + $(if ($env:PYTHONPATH) { ';' + $env:PYTHONPATH } else { '' })
Push-Location $repoRoot
try {
    $localPython = Join-Path $repoRoot '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $localPython)) { throw 'Run INSTALL.cmd first.' }
    & $localPython -X utf8 -m local_mode.cli @args
    $localExitCode = $LASTEXITCODE
} finally { Pop-Location }
exit $localExitCode
