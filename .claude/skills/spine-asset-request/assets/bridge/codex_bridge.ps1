# codex_bridge.ps1 -- file bridge between Claude (cloud session, no local shell) and the Codex CLI
# on this machine. Same pattern as Desktop\1062\Main\_reskin\codex_bridge.ps1, plus:
#   * parallel jobs, model auto-detect, settings in bridge_config.json (re-read every loop)
#   * self-restart: when this .ps1 file changes on disk it exits with code 3 and codex_bridge.cmd relaunches it
#   * a task whose expected output file is missing goes to briefs\failed\ instead of briefs\done\
#   * QuickEdit is turned off at start, so a click in the window cannot freeze the loop
#
# Claude drops task files into briefs\todo\*.md (optional first line "images: a.png,b.png";
# a line "Save the result as `out/xxx.png`" names the expected output).
# Stop: close the window, or create a file named STOP in this folder.

$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$self = $MyInvocation.MyCommand.Path
$selfStamp = (Get-Item $self).LastWriteTimeUtc
Set-Location $root

# --- keep the console from freezing --------------------------------------------------------
# A click in this window puts the console into QuickEdit "Select" mode (title starts with "Select"),
# which pauses every Write-Host and stalls the whole loop until a key is pressed. Turn QuickEdit off.
try {
    Add-Type -Name ConsoleMode -Namespace BridgeWin32 -ErrorAction Stop -MemberDefinition @'
[DllImport("kernel32.dll", SetLastError = true)] public static extern IntPtr GetStdHandle(int nStdHandle);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool GetConsoleMode(IntPtr hConsole, out uint mode);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool SetConsoleMode(IntPtr hConsole, uint mode);
'@
    $hIn = [BridgeWin32.ConsoleMode]::GetStdHandle(-10)
    [uint32]$conMode = 0
    if ([BridgeWin32.ConsoleMode]::GetConsoleMode($hIn, [ref]$conMode)) {
        $newMode = [uint32](($conMode -bor 0x80) -band (-bnot 0x40))   # set ENABLE_EXTENDED_FLAGS, clear ENABLE_QUICK_EDIT_MODE
        if ([BridgeWin32.ConsoleMode]::SetConsoleMode($hIn, $newMode)) { Write-Host "QuickEdit off: clicking this window no longer pauses the bridge." }
    }
} catch { Write-Host "could not turn off QuickEdit (bridge still works): $_" }
foreach ($d in "briefs\todo", "briefs\running", "briefs\done", "briefs\failed", "logs", "out") { New-Item -ItemType Directory -Force (Join-Path $root $d) | Out-Null }

function Find-Codex {
    $binRoot = Join-Path $env:LOCALAPPDATA "OpenAI\Codex\bin"
    if (Test-Path $binRoot) {
        $c = Get-ChildItem $binRoot -Recurse -Filter "codex.exe" -ErrorAction SilentlyContinue |
             Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($c) { return $c.FullName }
    }
    $cmd = Get-Command codex -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

function Read-Config {
    $cfg = @{ parallel = 3; interval = 15; effort = "medium"; model = ""; extra_args = @() }
    $p = Join-Path $root "bridge_config.json"
    if (Test-Path $p) {
        try {
            $j = Get-Content $p -Raw -Encoding UTF8 | ConvertFrom-Json
            foreach ($k in "parallel", "interval", "effort", "model") { if ($null -ne $j.$k -and "$($j.$k)" -ne "") { $cfg[$k] = $j.$k } }
            if ($j.extra_args) { $cfg.extra_args = @($j.extra_args) }
        } catch { Write-Host "bridge_config.json unreadable: $_" }
    }
    return $cfg
}

function Write-Status($state, $jobs, $msg, $model) {
    $list = { param($sub) @(Get-ChildItem (Join-Path $root "briefs\$sub\*.md") -ErrorAction SilentlyContinue | ForEach-Object { $_.BaseName }) }
    $outs = @(Get-ChildItem (Join-Path $root "out\*.png") -ErrorAction SilentlyContinue | ForEach-Object { "$($_.Name) $($_.Length)B $($_.LastWriteTime.ToString('s'))" })
    $o = [ordered]@{ state = $state; time = (Get-Date).ToString("s"); message = $msg; model = $model
        running = @($jobs.Keys); queued = (& $list "todo"); done = (& $list "done"); failed = (& $list "failed"); out = $outs }
    ($o | ConvertTo-Json -Depth 4) | Set-Content -Encoding UTF8 (Join-Path $root "logs\bridge_status.json")
}

# --- pick a model this Codex login accepts -------------------------------------------------
function Probe-Model($codex, $m) {
    $log = Join-Path $root "logs\probe_$($m -replace '[^\w\.-]','_').txt"
    $a = @("exec", "--skip-git-repo-check", "-s", "read-only", "-C", $root)
    if ($m) { $a += "-m"; $a += $m }
    $a += "Reply with the single word OK."
    $null | & $codex @a *> $log
    $txt = (Get-Content $log -Raw -ErrorAction SilentlyContinue)
    return ($LASTEXITCODE -eq 0 -and $txt -notmatch "not supported" -and $txt -notmatch '"status":\s*4\d\d')
}

function Choose-Model($codex, $cfg) {
    if ($cfg.model) { return $cfg.model }
    $cands = New-Object System.Collections.Generic.List[string]
    $cache = Join-Path $HOME ".codex\models_cache.json"
    if (Test-Path $cache) {
        try {
            $raw = Get-Content $cache -Raw -Encoding UTF8
            $slugs = [regex]::Matches($raw, '"slug"\s*:\s*"([^"]+)"') | ForEach-Object { $_.Groups[1].Value }
            ($slugs -join "`r`n") | Set-Content -Encoding UTF8 (Join-Path $root "logs\models_cache_slugs.txt")
            foreach ($s in $slugs) { if (-not $cands.Contains($s)) { $cands.Add($s) } }
        } catch {}
    }
    foreach ($s in "gpt-5.4", "gpt-5.4-codex", "gpt-5.3-codex", "gpt-5.2", "gpt-5.2-codex", "gpt-5.1-codex", "gpt-5-codex", "gpt-5", "") {
        if (-not $cands.Contains($s)) { $cands.Add($s) }
    }
    $tried = @()
    foreach ($m in $cands) {
        if ($m -match "mini|nano|oss|spark") { continue }
        Write-Host "probing model '$m' ..."
        $tried += $m
        if (Probe-Model $codex $m) {
            "chosen=$m`r`ntried=$($tried -join ', ')" | Set-Content -Encoding UTF8 (Join-Path $root "logs\model_choice.txt")
            return $m
        }
    }
    "chosen=NONE`r`ntried=$($tried -join ', ')" | Set-Content -Encoding UTF8 (Join-Path $root "logs\model_choice.txt")
    return $null
}

$jobs = @{}
$codex = Find-Codex
if (-not $codex) {
    Write-Status "error" $jobs "codex.exe not found (install the Codex desktop app or 'npm i -g @openai/codex', then 'codex login')" ""
    Write-Host "ERROR: codex.exe not found."
    exit 1
}
$ver = (& $codex --version 2>&1 | Select-Object -First 1)
"$codex | $ver | $env:COMPUTERNAME" | Set-Content -Encoding UTF8 (Join-Path $root "logs\which_machine.txt")
Write-Host "codex: $codex ($ver)"
Write-Host "bridge root: $root"

$cfg = Read-Config
Write-Status "probing" $jobs "choosing a model this Codex login accepts" ""
$model = Choose-Model $codex $cfg
if ($null -eq $model) {
    Write-Status "error" $jobs "no model accepted; see logs\probe_*.txt and logs\model_choice.txt" ""
    Write-Host "ERROR: no usable model. See logs\probe_*.txt"
    exit 1
}
Write-Host "model: '$model'"

$runner = {
    param($codex, $cargs, $log)
    $null | & $codex @cargs *> $log
    return $LASTEXITCODE
}

while ($true) {
    if (Test-Path (Join-Path $root "STOP")) { Write-Host "STOP file found, exiting."; break }
    $cfg = Read-Config
    if ($cfg.model -and $cfg.model -ne $model) { $model = $cfg.model; Write-Host "model changed to '$model'" }

    # collect finished jobs
    foreach ($name in @($jobs.Keys)) {
        $j = $jobs[$name]
        if ($j.State -ne "Running") {
            $code = (Receive-Job $j -ErrorAction SilentlyContinue | Select-Object -Last 1)
            Remove-Job $j -Force
            $jobs.Remove($name)
            $runPath = Join-Path $root "briefs\running\$name.md"
            $expected = $null
            $m2 = (Get-Content $runPath -Raw -Encoding UTF8 -ErrorAction SilentlyContinue) -match 'Save the result as `([^`]+)`'
            if ($m2) { $expected = Join-Path $root ($Matches[1] -replace '/', '\') }
            $ok = ($code -eq 0) -and (-not $expected -or (Test-Path $expected))
            $dest = if ($ok) { "done" } else { "failed" }
            Move-Item -Force $runPath (Join-Path $root "briefs\$dest\$name.md") -ErrorAction SilentlyContinue
            "exit=$code result=$dest expected=$expected finished=$((Get-Date).ToString('s')) model=$model" | Set-Content -Encoding UTF8 (Join-Path $root "logs\$name.exit.txt")
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] $dest $name (exit=$code)"
        }
    }

    # self-restart when the script was updated (only between jobs)
    if ($jobs.Count -eq 0 -and (Get-Item $self).LastWriteTimeUtc -ne $selfStamp) {
        Write-Status "restarting" $jobs "script updated, relaunching" $model
        Write-Host "script updated -> restarting"
        exit 3
    }

    # start new jobs
    $briefs = @(Get-ChildItem (Join-Path $root "briefs\todo\*.md") -ErrorAction SilentlyContinue | Sort-Object Name)
    foreach ($b in $briefs) {
        if ($jobs.Count -ge [int]$cfg.parallel) { break }
        $name = $b.BaseName
        $runPath = Join-Path $root "briefs\running\$name.md"
        Move-Item -Force $b.FullName $runPath
        $imgs = @()
        $line = (Get-Content $runPath -Encoding UTF8 | Where-Object { $_ -match '^images:\s*(.+)$' } | Select-Object -First 1)
        if ($line -match '^images:\s*(.+)$') {
            foreach ($p in ($Matches[1] -split ',')) { $p = $p.Trim(); $full = Join-Path $root $p; if ($p -and (Test-Path $full)) { $imgs += (Resolve-Path $full).Path } }
        }
        $cargs = @("exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", $root, "-c", "model_reasoning_effort=`"$($cfg.effort)`"")
        if ($model) { $cargs += "-m"; $cargs += $model }
        foreach ($x in $cfg.extra_args) { $cargs += "$x" }
        foreach ($i in $imgs) { $cargs += "-i"; $cargs += $i }
        $cargs += "-o"; $cargs += (Join-Path $root "logs\$name.last.txt")
        $cargs += "Do the task in briefs/running/$name.md (read briefs/00_style.md too). Use your built-in image generation tool (image_gen / imagegen skill) to create the image, then save it to the exact output path."
        $log = Join-Path $root "logs\$name.run.txt"
        $jobs[$name] = Start-Job -ScriptBlock $runner -ArgumentList $codex, $cargs, $log
        Write-Host "[$(Get-Date -Format 'HH:mm:ss')] start $name ($($imgs.Count) ref images)"
    }

    if ($jobs.Count -gt 0) { Write-Status "running" $jobs "" $model } else { Write-Status "idle" $jobs "waiting for briefs\todo\*.md" $model }
    Start-Sleep -Seconds ([int]$cfg.interval)
}
foreach ($j in $jobs.Values) { Stop-Job $j -ErrorAction SilentlyContinue }
Write-Status "stopped" @{} "bridge stopped" $model
