<#
.SYNOPSIS
  Hand a self-contained task to one of the three partner CLIs (Codex, agy, Claude Code), wait, return the result,
  and fall back automatically when a partner's quota is exhausted.

.DESCRIPTION
  Partners and how they are run (headless):
    codex   codex exec, task on stdin, final message via -o          (OpenAI quota)
    agy     agy -p "<read the task file>", JSON output                (Antigravity / Google quota)
    claude  ask-claude.ps1 of the delegate-to-claude-code skill        (same Anthropic quota as the main session)

  -To auto tries the partners in -Prefer order and skips any partner marked exhausted. A run whose output shows a
  usage/session/rate limit, quota, HTTP 429 or a login problem marks that partner exhausted (until the reset time
  printed in the message, otherwise +60 min) and moves on to the next partner. If every partner is exhausted the
  script exits 75 and prints ALL_PARTNERS_EXHAUSTED with the earliest recovery time: the caller does the task itself.

  State: C:\Users\ASUS\.claude\team-dispatch\status.json (availability), ledger.jsonl (one line per run),
         runs\<stamp>_<partner>_<name>\ (task.md, output.log, result.md).

.EXAMPLE
  pwsh -File dispatch.ps1 -TaskFile D:\work\task.md -Dir D:\Research\QoI-fix -Access write -Name audit-fix -OutFile D:\work\result.md
.EXAMPLE
  pwsh -File dispatch.ps1 -Status
#>
[CmdletBinding()]
param(
    [ValidateSet('auto', 'codex', 'agy', 'claude')]
    [string]$To = 'auto',
    [string]$TaskFile,
    [string]$Task,
    [string]$Dir = (Get-Location).Path,
    # read: no edits | write: edits inside -Dir (and network for git/gh) | full: no sandbox (dedicated worktree only)
    [ValidateSet('read', 'write', 'full')]
    [string]$Access = 'write',
    [string]$Prefer = 'codex,agy,claude',
    [string]$Model,
    [int]$TimeoutSec = 3600,
    [string]$OutFile,
    [string]$Name = 'task',
    [switch]$Status,
    [switch]$Reset
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8

$Root = 'C:\Users\ASUS\.claude\team-dispatch'
$StatusFile = Join-Path $Root 'status.json'
$Ledger = Join-Path $Root 'ledger.jsonl'
$Codex = 'D:\Download\npm-global\codex.cmd'
$Agy = 'C:\Users\ASUS\AppData\Local\agy\bin\agy.exe'
$AskClaude = 'C:\Users\ASUS\.claude\skills\delegate-to-claude-code\ask-claude.ps1'
New-Item -ItemType Directory -Force (Join-Path $Root 'runs') | Out-Null

# --- quota / login detection: verified wording of each CLI plus generic fallbacks ---
$QuotaRe = '(?i)(usage limit|session limit|rate[ _-]?limit|quota|RESOURCE_EXHAUSTED|insufficient_quota|\b429\b|exceeded your|out of credits|limit reached)'
$AuthRe = '(?i)(not logged in|please (log|sign) ?in|unauthori[sz]ed|\b401\b|authentication (failed|required)|login required)'

function Get-State {
    if (Test-Path $StatusFile) { return (Get-Content $StatusFile -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable) }
    return @{}
}
function Save-State($s) { $s | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 $StatusFile }

function Get-ResetTime([string]$text) {
    $now = Get-Date
    # agy: "Resets in 72h28m11s" (any of the d/h/m/s parts may be missing)
    if ($text -match '(?i)resets? in\s+((?:\d+\s*[dhms]\s*)+)') {
        $t = $now
        foreach ($p in [regex]::Matches($Matches[1], '(\d+)\s*([dhms])')) {
            $n = [int]$p.Groups[1].Value
            switch ($p.Groups[2].Value.ToLower()) { 'd' { $t = $t.AddDays($n) } 'h' { $t = $t.AddHours($n) } 'm' { $t = $t.AddMinutes($n) } 's' { $t = $t.AddSeconds($n) } }
        }
        if ($t -gt $now) { return $t }
    }
    if ($text -match '(?i)try again in (\d+)\s*(second|minute|hour)') {
        $n = [int]$Matches[1]
        switch -Regex ($Matches[2]) { 'second' { return $now.AddSeconds($n) } 'minute' { return $now.AddMinutes($n) } 'hour' { return $now.AddHours($n) } }
    }
    if ($text -match '(?i)(?:resets?|try again)\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*([ap]m)') {
        $h = [int]$Matches[1] % 12; if ($Matches[3] -ieq 'pm') { $h += 12 }
        $m = if ($Matches[2]) { [int]$Matches[2] } else { 0 }
        $t = $now.Date.AddHours($h).AddMinutes($m); if ($t -le $now) { $t = $t.AddDays(1) }
        return $t
    }
    return $now.AddMinutes(60)
}

if ($Reset) { Save-State @{}; 'partner status cleared'; exit 0 }
if ($Status) {
    $s = Get-State; $now = Get-Date
    foreach ($p in 'codex', 'agy', 'claude') {
        $e = $s[$p]
        if ($e -and [datetime]$e.until -gt $now) { '{0,-7} exhausted until {1}  ({2})' -f $p, $e.until, $e.reason }
        else { '{0,-7} available' -f $p }
    }
    if (Test-Path $Ledger) { ''; 'last runs:'; Get-Content $Ledger -Tail 8 -Encoding utf8 }
    exit 0
}

# --- task text ---
if ($TaskFile) { $TaskText = Get-Content -Raw -Encoding utf8 -LiteralPath $TaskFile }
elseif ($Task) { $TaskText = $Task }
else { throw 'give -Task or -TaskFile' }
$Dir = (Resolve-Path -LiteralPath $Dir).Path

function Join-Argv([string[]]$a) {
    # Start-Process joins an array with plain spaces; quote every element that needs it (Windows argv rules)
    ($a | ForEach-Object {
        if ($_ -match '[\s"]') { '"' + ($_ -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"' } else { $_ }
    }) -join ' '
}

function Invoke-Partner([string]$p, [string]$runDir) {
    $taskPath = Join-Path $runDir 'task.md'
    $resultPath = Join-Path $runDir 'result.md'
    $logPath = Join-Path $runDir 'output.log'
    Set-Content -Encoding utf8 -LiteralPath $taskPath -Value $TaskText
    switch ($p) {
        'codex' {
            $flags = switch ($Access) {
                'read' { @('-s', 'read-only') }
                'write' { @('-s', 'workspace-write', '-c', 'sandbox_workspace_write.network_access=true') }
                'full' { @('--dangerously-bypass-approvals-and-sandbox') }
            }
            $argv = @('exec', '--skip-git-repo-check', '-C', $Dir, '-o', $resultPath) + $flags
            if ($Access -eq 'write') {
                # a git worktree keeps its index and objects in the main repository's .git, outside -C: make it writable
                # so Codex can commit (verified 2026-10-08: without this, staging fails on .git\objects\...lock)
                $common = & git -C $Dir rev-parse --path-format=absolute --git-common-dir 2>$null
                if ($LASTEXITCODE -eq 0 -and $common) { $argv += @('--add-dir', $common.Trim()) }
            }
            if ($Model) { $argv += @('-m', $Model) }
            $argv += '-'
            $psi = @{ FilePath = $Codex; ArgumentList = (Join-Argv $argv); RedirectStandardInput = $taskPath }
        }
        'agy' {
            $flags = switch ($Access) {
                'read' { @('--mode', 'plan') }
                default { @('--dangerously-skip-permissions') }
            }
            $prompt = "Read the task file $taskPath and carry it out exactly. Your working directory is $Dir. " +
                      "When done, write your final report (numbers first) to $resultPath and also print it."
            $argv = @('--output-format', 'json') + $flags + @('--add-dir', $Dir, '--add-dir', $runDir)
            if ($Model) { $argv += @('--model', $Model) }
            $argv += "--print=$prompt"
            $psi = @{ FilePath = $Agy; ArgumentList = (Join-Argv $argv) }
        }
        'claude' {
            $perm = switch ($Access) { 'read' { 'plan' } 'write' { 'acceptEdits' } 'full' { 'bypassPermissions' } }
            $argv = @('-NoProfile', '-File', $AskClaude, '-TaskFile', $taskPath, '-Dir', $Dir, '-Permissions', $perm,
                      '-OutFile', $resultPath, '-TimeoutSec', $TimeoutSec)
            if ($Model) { $argv += @('-Model', $Model) }
            $psi = @{ FilePath = 'pwsh'; ArgumentList = (Join-Argv $argv) }
        }
    }
    $proc = Start-Process @psi -WorkingDirectory $Dir -NoNewWindow -PassThru `
        -RedirectStandardOutput $logPath -RedirectStandardError "$logPath.err"
    $null = $proc.Handle
    $done = $proc.WaitForExit($TimeoutSec * 1000)
    if (-not $done) { & taskkill /T /F /PID $proc.Id | Out-Null; $code = 124 } else { $code = $proc.ExitCode }
    $out = ((Get-Content -Raw -Encoding utf8 -LiteralPath $logPath -ErrorAction SilentlyContinue) + "`n" +
            (Get-Content -Raw -Encoding utf8 -LiteralPath "$logPath.err" -ErrorAction SilentlyContinue))
    $result = Get-Content -Raw -Encoding utf8 -LiteralPath $resultPath -ErrorAction SilentlyContinue
    if ($p -eq 'agy') {
        try {
            $j = ($out -split "`n" | Where-Object { $_ -match '^\s*\{.*"status"' } | Select-Object -Last 1) | ConvertFrom-Json
            if (-not $result -and $j.response) { $result = $j.response; Set-Content -Encoding utf8 $resultPath $result }
            if ($j.status -ne 'SUCCESS') { $code = if ($code -eq 0) { 1 } else { $code } }
        } catch { }
    }
    $kind = 'ok'
    if ($code -eq 124) { $kind = 'timeout' }
    elseif ($code -ne 0 -or -not $result) {
        if ($out -match $QuotaRe) { $kind = 'quota' } elseif ($out -match $AuthRe) { $kind = 'auth' } else { $kind = 'error' }
    }
    return @{ kind = $kind; code = $code; result = $result; log = $out }
}

$order = if ($To -eq 'auto') { $Prefer.Split(',') | ForEach-Object { $_.Trim() } } else { @($To) }
$state = Get-State
foreach ($p in $order) {
    $e = $state[$p]
    if ($e -and [datetime]$e.until -gt (Get-Date)) { Write-Host "[dispatch] $p exhausted until $($e.until); skipping"; continue }
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $runDir = Join-Path $Root "runs\${stamp}_${p}_$Name"
    New-Item -ItemType Directory -Force $runDir | Out-Null
    Write-Host "[dispatch] $Name -> $p (access $Access, dir $Dir, run $runDir)"
    $r = Invoke-Partner $p $runDir
    $line = [ordered]@{ time = (Get-Date).ToString('s'); name = $Name; partner = $p; access = $Access; dir = $Dir;
                       kind = $r.kind; exit = $r.code; run = $runDir }
    Add-Content -Encoding utf8 $Ledger ($line | ConvertTo-Json -Compress)
    if ($r.kind -eq 'ok') {
        if ($OutFile) { Set-Content -Encoding utf8 -LiteralPath $OutFile -Value $r.result }
        Write-Output $r.result
        exit 0
    }
    if ($r.kind -in 'quota', 'auth') {
        $until = if ($r.kind -eq 'quota') { Get-ResetTime $r.log } else { (Get-Date).AddHours(12) }
        $state[$p] = @{ until = $until.ToString('s'); reason = $r.kind }
        Save-State $state
        Write-Host "[dispatch] $p $($r.kind): marked unavailable until $($until.ToString('s')); trying the next partner"
        continue
    }
    # error / timeout: the partner is available but the task failed; report instead of silently retrying elsewhere
    Write-Host "[dispatch] $p ended with $($r.kind) (exit $($r.code)); see $runDir\output.log"
    Write-Output "PARTNER_FAILED: $p $($r.kind) (exit $($r.code)); log $runDir\output.log"
    exit 1
}
$state = Get-State
$next = ($state.Values | ForEach-Object { [datetime]$_.until } | Sort-Object | Select-Object -First 1)
Write-Output "ALL_PARTNERS_EXHAUSTED or failed; earliest recovery: $next. Do the task in the main session."
exit 75
