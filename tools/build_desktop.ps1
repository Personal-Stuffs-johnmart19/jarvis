#Requires -Version 7.0
param([switch]$CheckOnly, [switch]$Interactive)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$isInteractive = $Interactive -or ($env:JARVIS_INTERACTIVE_BUILD -eq '1')
. (Join-Path $PSScriptRoot 'hidden_console.ps1')
if ($IsWindows -and -not $isInteractive -and -not (Test-JarvisHiddenConsole)) {
    $switches = @($PSBoundParameters.Keys | Where-Object { [bool]$PSBoundParameters[$_] } | ForEach-Object { '-' + $_ })
    exit (Invoke-JarvisHiddenScript -ScriptPath $PSCommandPath -Arguments $switches -WorkingDirectory $repoRoot)
}
Set-Location -LiteralPath $repoRoot
. (Join-Path $PSScriptRoot 'use_node.ps1')
$localCargo = Join-Path $repoRoot '.cache/desktop-toolchain/cargo'
if (Test-Path (Join-Path $localCargo 'bin/cargo.exe')) {
    $env:CARGO_HOME = $localCargo
    $env:RUSTUP_HOME = Join-Path $repoRoot '.cache/desktop-toolchain/rustup'
    $env:PATH = (Join-Path $localCargo 'bin') + ';' + $env:PATH
}
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw 'Для сборки установите Rust MSVC и Visual Studio C++ Build Tools. Обычный запуск START.cmd их не требует.' }
$pnpmCommand = Get-Command pnpm -ErrorAction SilentlyContinue
$nodeCommand = Get-Command node -ErrorAction Stop
$bundledPnpm = Join-Path (Split-Path $nodeCommand.Source) '../node_modules/pnpm/bin/pnpm.cjs'
$logDir = Join-Path $repoRoot '.cache'
function Invoke-Pnpm {
    param(
        [string[]]$Arguments,
        [string]$LogName = '',
        [string]$SuccessMessage = ''
    )
    if ($isInteractive -and $LogName) {
        New-Item -ItemType Directory -Path $logDir -Force | Out-Null
        $logPath = Join-Path $logDir $LogName
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        if ($pnpmCommand) { & $pnpmCommand.Source @Arguments *>&1 | Set-Content -LiteralPath $logPath -Encoding UTF8 }
        elseif (Test-Path $bundledPnpm) { & $nodeCommand.Source $bundledPnpm @Arguments *>&1 | Set-Content -LiteralPath $logPath -Encoding UTF8 }
        else { throw 'Установите pnpm 11 для сборки frontend.' }
        $exitCode = $LASTEXITCODE
        $sw.Stop()
        if ($exitCode -ne 0) {
            if (Test-Path -LiteralPath $logPath) {
                Get-Content -LiteralPath $logPath | ForEach-Object { Write-Host $_ }
            }
            throw "Ошибка pnpm (подробности в $logPath)"
        }
        if ($SuccessMessage) {
            $elapsed = $sw.Elapsed.TotalSeconds.ToString('F1', [System.Globalization.CultureInfo]::InvariantCulture)
            Write-Host ("  OK: {0} ({1}s)" -f $SuccessMessage, $elapsed)
        }
        return
    }
    if ($pnpmCommand) { & $pnpmCommand.Source @Arguments }
    elseif (Test-Path $bundledPnpm) { & $nodeCommand.Source $bundledPnpm @Arguments }
    else { throw 'Установите pnpm 11 для сборки frontend.' }
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка pnpm' }
}
Push-Location apps/desktop
try {
    if ($isInteractive) { Write-Host '[1/3] Checking desktop frontend dependencies...' }
    Invoke-Pnpm -Arguments @('install','--frozen-lockfile','--ignore-scripts') -LogName 'build-pnpm.log' -SuccessMessage 'Frontend dependencies ready'
    if ($isInteractive) { Write-Host '[2/3] Building desktop frontend (TypeScript + Vite)...' }
    Invoke-Pnpm -Arguments @('run','build') -LogName 'build-frontend.log' -SuccessMessage 'Frontend bundle built'
    if ($CheckOnly) {
        if ($isInteractive) { Write-Host '[3/3] Checking Rust desktop host (cargo check)...' }
        cargo check --manifest-path src-tauri/Cargo.toml --locked
    }
    else {
        if ($isInteractive) { Write-Host '[3/3] Compiling Tauri Rust release binary...' }
        cargo build --release --manifest-path src-tauri/Cargo.toml --locked
    }
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка Rust' }
    if ($CheckOnly -and $isInteractive) { Write-Host '  OK: Rust desktop host check passed' }
    if (-not $CheckOnly) {
        $destination = Join-Path $repoRoot 'desktop-bin'
        New-Item -ItemType Directory -Path $destination -Force | Out-Null
        # Версионное имя позволяет обновиться, не закрывая работающий Jarvis.
        $source = 'src-tauri/target/release/jarvis-desktop.exe'
        $hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant()
        $filename = "jarvis-desktop-$hash.exe"
        $binary = Join-Path $destination $filename
        if (-not (Test-Path -LiteralPath $binary)) {
            Copy-Item -LiteralPath $source -Destination $binary
        }
        if ((Get-FileHash -LiteralPath $binary -Algorithm SHA256).Hash.ToLowerInvariant() -ne $hash) { throw 'Контрольная сумма сборки не совпала.' }
        $manifest = Join-Path $destination 'manifest.json'
        $pending = Join-Path $destination 'manifest.pending.json'
        @{ version='0.1.0'; platform='windows-x86_64'; file=$filename; sha256=$hash } | ConvertTo-Json | Set-Content -LiteralPath $pending -Encoding UTF8
        if (Test-Path -LiteralPath $manifest) {
            $backup = Join-Path $destination 'manifest.previous.json'
            [System.IO.File]::Replace($pending, $manifest, $backup)
            Remove-Item -LiteralPath $backup
        }
        else { [System.IO.File]::Move($pending, $manifest) }
        # Retire obsolete root jarvis-desktop-*.exe binaries while preserving desktop-bin/companions/.
        Get-ChildItem -LiteralPath $destination -File -Filter 'jarvis-desktop-*.exe' |
            Where-Object { $_.Name -ne $filename } |
            ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue }
        if ($isInteractive) { Write-Host ("  OK: Built desktop-bin/{0}" -f $filename) }
    }
} finally { Pop-Location }
