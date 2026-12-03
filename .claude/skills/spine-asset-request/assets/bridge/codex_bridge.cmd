@echo off
rem Double-click to start the Claude <-> Codex bridge. Keep this window open; close it (or create a file named STOP) to stop.
cd /d "%~dp0"
:run
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0codex_bridge.ps1" %*
if %ERRORLEVEL%==3 goto run
echo.
echo bridge stopped.
pause
