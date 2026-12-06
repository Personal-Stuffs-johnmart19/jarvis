@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0"
if errorlevel 1 exit /b 1

set "PYTHONPATH=%~dp0backend;%PYTHONPATH%"
if /i "%~1"=="--setup" goto force_setup
if /i "%~1"=="--repair" goto force_setup
if /i "%~1"=="--cli" goto run_cli

call :ensure_desktop_binary
if errorlevel 1 goto end_fail

if not exist "%~dp0.venv\Scripts\pythonw.exe" goto auto_setup
if not exist "data\setup-complete.txt" goto auto_setup
findstr /x /c:"unified-v4" "data\setup-complete.txt" >nul
if errorlevel 1 goto auto_setup

:launch
start "" /b "%~dp0.venv\Scripts\pythonw.exe" -X utf8 -m local_mode.launch %*
if errorlevel 1 goto launch_failed
popd
exit /b 0

:force_setup
shift
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\setup_local.ps1" %1 %2 %3 %4 %5 %6 %7 %8 %9
if errorlevel 1 goto setup_failed
call :ensure_desktop_binary
if errorlevel 1 goto end_fail
goto launch

:auto_setup
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\setup_local.ps1"
if errorlevel 1 goto setup_failed
goto launch

:run_cli
shift
if not exist "%~dp0.venv\Scripts\python.exe" (
    echo Jarvis environment is not set up yet. Run START.cmd first.
    popd
    exit /b 1
)
"%~dp0.venv\Scripts\python.exe" -X utf8 -m local_mode.cli %1 %2 %3 %4 %5 %6 %7 %8 %9
set "CLI_CODE=%ERRORLEVEL%"
popd
exit /b %CLI_CODE%

:ensure_desktop_binary
set "JARVIS_EXE="
if exist "desktop-bin\manifest.json" (
    for /f "tokens=2 delims=:," %%A in ('findstr /c:"\"file\"" "desktop-bin\manifest.json"') do (
        for /f "tokens=* delims= " %%B in ("%%A") do set "JARVIS_EXE=desktop-bin\%%~B"
    )
)
if defined JARVIS_EXE if exist "%JARVIS_EXE%" exit /b 0
echo.
echo Jarvis desktop binary is missing in desktop-bin\.
set /p "REBUILD_ANSWER=Rebuild Jarvis desktop binary now? [Y/N]: "
if /i "%REBUILD_ANSWER%"=="Y" (
    call "%~dp0BUILD.cmd"
    exit /b %ERRORLEVEL%
)
echo Build skipped. Run BUILD.cmd when ready to build the desktop binary.
exit /b 1

:setup_failed
echo.
echo Could not prepare Jarvis. See the error above. Run START.cmd --repair to retry.
pause
popd
exit /b 1

:launch_failed
echo.
echo Could not start Jarvis. See data\logs\startup.log or run START.cmd --repair.
pause
popd
exit /b 1

:end_fail
pause
popd
exit /b 1
