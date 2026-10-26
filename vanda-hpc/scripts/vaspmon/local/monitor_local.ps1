param([Parameter(Mandatory=$true)][string]$Config)
$Cfg = Get-Content -LiteralPath $Config -Raw -Encoding UTF8 | ConvertFrom-Json
if (-not $Cfg.local_folder -or -not $Cfg.remote_folder -or -not $Cfg.campaign_config -or $Cfg.expected_count -lt 1) { throw 'Invalid local campaign config' }
if (-not (Test-Path -LiteralPath $Cfg.local_folder)) { New-Item -ItemType Directory -Path $Cfg.local_folder | Out-Null }
# DynSMSI stage 7 (first C-H cleavage of CH4, four models, 20 jobs), local side of the REPORT-ONLY monitor.
# Windows Task Scheduler runs this every 5 h (task "vanda-stage7-monitor-5h"; the interval is the trigger repetition,
# adjustable from the monitor hub). Adapted from monitor_d3.ps1.
# 1. uploads monitor_stage7.py to /scratch/junbotong/Dynamic_SMSI_stage7_first_CH_cleavage_20261015/monitor/ and runs
#    it on the Vanda login node (no PBS action there; only a silent allocation refresh);
# 2. stores the report and the remote state here, writes hub_status.json, appends actions to monitor_actions.md,
#    shows a toast;
# 3. ATTENTION items -> claude_takeover_stage7.ps1 in the background (headless Claude Code CLI, diagnose + report,
#    no resubmission), unless the same items were already handled;
# 4. DONE -> copy results/stage7_table.md and E_stage7.txt from Vanda into ..\results\, hub done, task disables itself.
# Windows PowerShell 5.1 compatible; ASCII only (report text is UTF-8 from the server).
$ErrorActionPreference = 'Continue'
$env:PSModulePath = [Environment]::GetEnvironmentVariable('PSModulePath', 'Machine')   # do not inherit PowerShell 7 module paths
function Sha256File([string]$p) { $s = [Security.Cryptography.SHA256]::Create(); try { -join ($s.ComputeHash([IO.File]::ReadAllBytes($p)) | ForEach-Object { $_.ToString('X2') }) } finally { $s.Dispose() } }
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
$Here     = $Cfg.local_folder
$Stage    = Split-Path -Parent $Here
$ActMd    = Join-Path $Here 'monitor_actions.md'
$NextFile = Join-Path $Here 'NEXT_CHECK.txt'
$LocalSt  = Join-Path $Here 'local_state.json'
$TaskName = $Cfg.task_name
$RDir     = $Cfg.remote_folder
$Remote   = "python3 $($Cfg.remote_tool_folder)/runner.py $($Cfg.remote_tool_folder)/$($Cfg.remote_config)"
$RemoteSt = "cat $RDir/monitor/state.json"
$ResDir   = Split-Path -Parent $Cfg.table_local
$LocalTab = $Cfg.table_local
$LocalE   = $Cfg.energies_local
$Utf8     = New-Object System.Text.UTF8Encoding($false)
$Stamp    = Get-Date -Format 'yyyyMMdd_HHmm'

# interval (h) = the task's trigger repetition, so "next" stays right when the hub changes it
$IntervalH = [double]$Cfg.interval_h
try {
    $rep = (Get-ScheduledTask -TaskName $TaskName -ErrorAction Stop).Triggers[0].Repetition.Interval
    if ($rep) { $IntervalH = [Xml.XmlConvert]::ToTimeSpan($rep).TotalHours }
} catch { }

function Show-Toast([string]$Title, [string]$Body) {
    try {
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
        $t = [Security.SecurityElement]::Escape($Title); $b = [Security.SecurityElement]::Escape($Body)
        $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xml.LoadXml("<toast><visual><binding template=`"ToastGeneric`"><text>$t</text><text>$b</text></binding></visual></toast>")
        $app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show((New-Object Windows.UI.Notifications.ToastNotification $xml))
    } catch { }
}

$ls = @{ ssh_fail = 0; last_ok = '' }
if (Test-Path $LocalSt) {
    try { $j = [IO.File]::ReadAllText($LocalSt, [Text.Encoding]::UTF8) | ConvertFrom-Json; $ls.ssh_fail = [int]$j.ssh_fail; $ls.last_ok = "$($j.last_ok)" } catch { }
}
function Save-LocalState { [IO.File]::WriteAllText($LocalSt, ($ls | ConvertTo-Json -Compress), $Utf8) }

# Upload the complete library and configured campaign before every round.
& ssh -o BatchMode=yes -o ConnectTimeout=30 vanda "mkdir -p $RDir/monitor $($Cfg.remote_tool_folder)" *> $null
$uploadOk = $LASTEXITCODE -eq 0
& scp -r -q -o BatchMode=yes -o ConnectTimeout=30 "$($Cfg.tool_folder)/*" "vanda:$($Cfg.remote_tool_folder)/" *> $null
$uploadOk = $uploadOk -and ($LASTEXITCODE -eq 0)
& scp -q -o BatchMode=yes -o ConnectTimeout=30 $Cfg.campaign_config "vanda:$($Cfg.remote_tool_folder)/$($Cfg.remote_config)" *> $null
$uploadOk = $uploadOk -and ($LASTEXITCODE -eq 0)
$CampaignCfg = Get-Content -LiteralPath $Cfg.campaign_config -Raw -Encoding UTF8 | ConvertFrom-Json
if ($CampaignCfg.hooks) {
    $HookLocal = Join-Path (Split-Path -Parent $Cfg.campaign_config) $CampaignCfg.hooks
    $RemoteCfgDir = $Cfg.remote_config -replace '/[^/]+$', ''
    & scp -q -o BatchMode=yes -o ConnectTimeout=30 $HookLocal "vanda:$($Cfg.remote_tool_folder)/$RemoteCfgDir/$($CampaignCfg.hooks)" *> $null
    $uploadOk = $uploadOk -and ($LASTEXITCODE -eq 0)
}

if ($uploadOk) {
$raw = & ssh -o BatchMode=yes -o ConnectTimeout=30 -o ServerAliveInterval=30 vanda $Remote 2>&1 |
       Where-Object { $_ -notmatch 'post-quantum|store now|openssh.com/pq|Authorized users' } | Out-String
} else { $raw = 'Monitor upload failed; remote runner was not executed.' }

# hub_status.json for the monitor hub (schema D:\Research\Monitor\hub\hub_status.schema.json)
$HubFile = Join-Path $Here 'hub_status.json'
$Results = @(
    @{ label = $Cfg.table_label; path = $LocalTab },
    @{ label = $Cfg.energies_label; path = $LocalE })
function Write-Hub($obj) {
    $obj | Add-Member -NotePropertyName updated -NotePropertyValue ((Get-Date).ToString('s')) -Force
    $obj | Add-Member -NotePropertyName next -NotePropertyValue ((Get-Date).AddHours($IntervalH).ToString('s')) -Force
    $obj | Add-Member -NotePropertyName results -NotePropertyValue $Results -Force
    [IO.File]::WriteAllText($HubFile, ($obj | ConvertTo-Json -Depth 8), $Utf8)
}

if (-not $uploadOk -or $raw -notmatch '===REPORT===') {
    # SSH failure is not compute failure (maintenance, login-node or network trouble): report, never act.
    $ls.ssh_fail += 1; Save-LocalState
    try {
        $h = $null
        if (Test-Path $HubFile) { $h = [IO.File]::ReadAllText($HubFile, [Text.Encoding]::UTF8) | ConvertFrom-Json }
        if (-not $h) { $h = New-Object PSObject -Property @{ headline = 'ssh failed'; done = $false; attention = @(); table = @{ cols = @(); rows = @(); tags = @() } } }
        $h | Add-Member -NotePropertyName error -NotePropertyValue ("ssh/remote monitor failed ($($ls.ssh_fail) in a row): " + ($raw.Trim() -split "`n" | Select-Object -Last 1)) -Force
        Write-Hub $h
    } catch { }
    $msg = "# $($Cfg.toast_title) monitor $(Get-Date -Format 'yyyy-MM-dd HH:mm') SGT`r`n`r`nssh/remote monitor FAILED ($($ls.ssh_fail) in a row):`r`n`r`n$raw"
    [IO.File]::WriteAllText((Join-Path $Here 'status_latest.md'), $msg, $Utf8)
    [IO.File]::AppendAllText((Join-Path $Here 'monitor_local.log'), "$msg`r`n`r`n", $Utf8)
    $last = ($raw.Trim() -split "`n" | Select-Object -Last 1)
    if ($ls.ssh_fail -ge 3) { Show-Toast "Vanda unreachable $($ls.ssh_fail)x in a row" "maintenance? last ok: $($ls.last_ok)  $last" }
    else { Show-Toast "$($Cfg.toast_title) monitor: ssh failed" $last }
    exit 1
}

function Section([string]$name) {
    $m = [regex]::Match($raw, "===$name===\r?\n(.*?)(?=\r?\n===[A-Z]+===|\s*$)", 'Singleline')
    if ($m.Success) { return $m.Groups[1].Value.Trim() } else { return '' }
}
$report = Section 'REPORT'
$acts   = Section 'ACTIONS'
$attnT  = Section 'ATTN'
$toast  = Section 'TOAST'
$flags  = Section 'FLAGS'
$attn   = $flags -match 'ATTENTION=1'
$done   = $flags -match 'DONE=1'
$ls.ssh_fail = 0; $ls.last_ok = (Get-Date).ToString('yyyy-MM-dd HH:mm'); Save-LocalState
try { $stj = & ssh -o BatchMode=yes -o ConnectTimeout=30 vanda $RemoteSt 2>$null | Out-String; if ($stj -match '"systems"') { [IO.File]::WriteAllText((Join-Path $Here 'state_remote.json'), $stj, $Utf8) } } catch { }

[IO.File]::WriteAllText((Join-Path $Here 'status_latest.md'), "$report`r`n", $Utf8)
[IO.File]::WriteAllText((Join-Path $Here "status_$Stamp.md"), "$report`r`n", $Utf8)
[IO.File]::AppendAllText((Join-Path $Here 'monitor_local.log'), "$report`r`n`r`n", $Utf8)
try { . (Join-Path $PSScriptRoot 'records.ps1'); [IO.File]::WriteAllText((Join-Path $RecDir "monitor_$Stamp.md"), "$report`r`n", $Utf8); Update-Index } catch { }

# at DONE: fetch the deliverables so the hub lists existing files
$doneOk = $false; $doneErr = ''
if ($done) {
    try {
        if (-not (Test-Path $ResDir)) { New-Item -ItemType Directory -Path $ResDir | Out-Null }
        $EnergyDir = Split-Path -Parent $LocalE
        if (-not (Test-Path $EnergyDir)) { New-Item -ItemType Directory -Path $EnergyDir | Out-Null }
        & scp -q -o BatchMode=yes -o ConnectTimeout=30 "vanda:$RDir/$($Cfg.table_remote)" "$LocalTab.part" *> $null
        $tableFetched = $LASTEXITCODE -eq 0
        & scp -q -o BatchMode=yes -o ConnectTimeout=30 "vanda:$RDir/$($Cfg.energies_remote)" "$LocalE.part" *> $null
        $energyFetched = $LASTEXITCODE -eq 0
        $n = 0
        if (Test-Path "$LocalE.part") { $n = @([IO.File]::ReadAllLines("$LocalE.part") | Where-Object { $_ -match '^\S+ -?\d+\.\d+$' }).Count }
        if ($tableFetched -and $energyFetched -and (Test-Path "$LocalTab.part") -and (Get-Item "$LocalTab.part").Length -gt 0 -and $n -eq $Cfg.expected_count) {
            Move-Item -Force "$LocalTab.part" $LocalTab; Move-Item -Force "$LocalE.part" $LocalE; $doneOk = $true
        } else { $doneErr = "$($Cfg.table_remote) or $($Cfg.energies_remote) missing on Vanda, or energy file has $n of $($Cfg.expected_count) lines" }
    } catch { $doneErr = "DONE handling failed: $($_.Exception.Message)" }
}
try {
    $h = (Section 'HUB') | ConvertFrom-Json
    $combinedError = (@("$($h.error)", $doneErr) | Where-Object { $_ }) -join '; '
    $h | Add-Member -NotePropertyName error -NotePropertyValue $combinedError -Force
    $h | Add-Member -NotePropertyName working -NotePropertyValue '' -Force
    if ($done) { $h | Add-Member -NotePropertyName done -NotePropertyValue $doneOk -Force }
    Write-Hub $h
} catch { }

if ($acts) {
    $lines = ($acts -split "\r?\n" | Where-Object { $_.Trim() } | ForEach-Object { "- $_" }) -join "`r`n"
    $hdr = [char]0x81EA + [char]0x52A8 + [char]0x76D1 + [char]0x63A7   # "auto monitor" in Chinese, kept ASCII-safe
    [IO.File]::AppendAllText($ActMd, "`r`n## $(Get-Date -Format 'yyyy-MM-dd HH:mm') SGT - $hdr`r`n$lines`r`n", $Utf8)
}

if ($done -and $doneOk) {
    [IO.File]::WriteAllText($NextFile, "DONE`r`n", $Utf8)
    Show-Toast "$($Cfg.toast_title): all $($Cfg.expected_count) jobs done" "$($Cfg.table_local) and $($Cfg.energies_local) fetched."
    try { Disable-ScheduledTask -TaskName $TaskName -ErrorAction Stop | Out-Null } catch { }
    exit 0
}
if ($done) { Show-Toast "$($Cfg.toast_title): done on Vanda, local step failed" $doneErr }
[IO.File]::WriteAllText($NextFile, ((Get-Date).AddHours($IntervalH).ToString('yyyy-MM-ddTHH:mm:sszzz') + "`r`n"), $Utf8)

if ($attn -and $attnT) {
    $attnFile = Join-Path $Here 'attention_latest.txt'
    [IO.File]::WriteAllText($attnFile, "$attnT`r`n", $Utf8)
    $hash = (Sha256File $attnFile)
    $skip = $false
    $lastF = Join-Path $Here 'claude_takeover_last.json'
    if (Test-Path $lastF) {
        try {
            $l = [IO.File]::ReadAllText($lastF, [Text.Encoding]::UTF8) | ConvertFrom-Json
            # same items, already handled successfully -> they are waiting for the user; do not spend another run
            if ($l.ok -and $l.hash -eq $hash) { $skip = $true }
        } catch { }
    }
    if ($skip) {
        Show-Toast "$($Cfg.toast_title): waiting for you" "Claude already handled these items; see monitor\claude_takeover_latest.md. $toast"
    } else {
        Start-Process -FilePath 'powershell.exe' -WindowStyle Hidden -ArgumentList @(
            '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$(Join-Path $PSScriptRoot 'claude_takeover.ps1')`"",
            '-Config', "`"$Config`"", '-AttnFile', "`"$attnFile`"")
        Show-Toast "$($Cfg.toast_title): needs attention -> Claude CLI taking over" $toast
    }
} elseif (-not $done) {
    Show-Toast "$($Cfg.toast_title)" $toast
}
exit 0
