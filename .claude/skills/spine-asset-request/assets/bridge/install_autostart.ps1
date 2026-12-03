# install_autostart.ps1 -- one-time setup: start codex_bridge.cmd (minimized) when you log in to Windows.
# Undo: run with -Remove, or delete "Codex bridge.lnk" from the Startup folder (Win+R -> shell:startup).
# -ShortcutDir is only for testing (put the shortcut somewhere other than the Startup folder).
param([switch]$Remove, [string]$ShortcutDir = "")

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $ShortcutDir) { $ShortcutDir = [Environment]::GetFolderPath('Startup') }
$lnk = Join-Path $ShortcutDir 'Codex bridge.lnk'

if ($Remove) {
    if (Test-Path $lnk) { Remove-Item $lnk -Force; Write-Host "Removed: $lnk" } else { Write-Host "Not installed: $lnk" }
    exit 0
}

$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$s.TargetPath = Join-Path $root 'codex_bridge.cmd'
$s.WorkingDirectory = $root
$s.WindowStyle = 7
$s.Save()
Write-Host "Created: $lnk"
Write-Host "-> $($s.TargetPath)"
Write-Host "The bridge will start (minimized) next time you log in. To start it now, double-click codex_bridge.cmd."
