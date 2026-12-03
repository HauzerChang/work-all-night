@echo off
rem One-time setup: start the Codex bridge (minimized) when you log in to Windows.
rem Undo: "install_autostart.cmd -Remove", or delete "Codex bridge.lnk" in Win+R -> shell:startup.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_autostart.ps1" %*
echo.
pause
