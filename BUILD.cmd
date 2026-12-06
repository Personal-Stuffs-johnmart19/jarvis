@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0"
if errorlevel 1 exit /b 1

set "PWSH="
for /f "delims=" %%P in ('where pwsh.exe 2^>nul') do if not defined PWSH set "PWSH=%%P"
if not defined PWSH (
    echo PowerShell 7 ^(pwsh.exe^) is required to build Jarvis. Install PowerShell 7 and retry.
    pause
    popd
    exit /b 1
)

set "JARVIS_INTERACTIVE_BUILD=1"
if /i "%~1"=="--check" (
    "%PWSH%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\build_desktop.ps1" -CheckOnly -Interactive
) else (
    "%PWSH%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\build_desktop.ps1" -Interactive %*
)
if errorlevel 1 (
    echo.
    echo Jarvis build did not complete. See the error above.
    pause
    popd
    exit /b 1
)
echo.
echo Jarvis build complete. Run START.cmd to launch.
popd
exit /b 0
