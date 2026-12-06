$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot
try {
    $localPython = Join-Path $repoRoot '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $localPython)) { throw 'Run INSTALL.cmd first.' }
    & $localPython -X utf8 (Join-Path $repoRoot 'start_local.py') @args
    $localExitCode = $LASTEXITCODE
} finally { Pop-Location }
exit $localExitCode
