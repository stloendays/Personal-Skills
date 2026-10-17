# open-chrome.ps1 — start the user's own Google Chrome (default profile, so the signed-in Claude in Chrome
# extension loads) when the Claude in Chrome tools report "not connected", optionally opening a URL.
#
# Usage:
#   pwsh -File open-chrome.ps1                         # start Chrome if it is not running
#   pwsh -File open-chrome.ps1 -Url https://docs.qq.com/desktop/
#   pwsh -File open-chrome.ps1 -Status                 # report only, start nothing
#
# The process is created through WMI (Win32_Process.Create), so its parent is WmiPrvSE and it does not belong to
# the caller's job object: a Chrome started from a cdesktop turn survives the end of that turn. If Chrome is
# already running, a -Url is handed to the running instance (chrome.exe <url> exits immediately) and nothing else
# changes. No other profile, no remote-debugging port, no flags that alter the user's browser.
param(
  [string]$Url = "",
  [int]$WaitSeconds = 20,
  [switch]$Status
)
$ErrorActionPreference = "Stop"

function Find-Chrome {
  $cands = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
  )
  foreach ($k in "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
                 "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe") {
    try { $cands += (Get-ItemProperty -Path $k -ErrorAction Stop).'(default)' } catch {}
  }
  foreach ($c in $cands) { if ($c -and (Test-Path $c)) { return (Resolve-Path $c).Path } }
  throw "chrome.exe not found (Program Files, LocalAppData, App Paths)"
}

function Get-ChromeMain {
  # browser processes only (renderers/GPU carry a --type= switch)
  Get-CimInstance Win32_Process -Filter "Name = 'chrome.exe'" |
    Where-Object { $_.CommandLine -notmatch '--type=' }
}

$exe = Find-Chrome
$running = @(Get-ChromeMain)
if ($Status) {
  [pscustomobject]@{ chrome = $exe; running = ($running.Count -gt 0); browser_pids = ($running.ProcessId -join ",") } |
    ConvertTo-Json -Compress
  return
}

$cmd = "`"$exe`""
if ($Url) { $cmd += " `"$Url`"" }

if ($running.Count -gt 0 -and -not $Url) {
  [pscustomobject]@{ action = "none"; reason = "already running"; browser_pids = ($running.ProcessId -join ",") } |
    ConvertTo-Json -Compress
  return
}

$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd }
if ($r.ReturnValue -ne 0) { throw "Win32_Process.Create failed with code $($r.ReturnValue)" }

if ($running.Count -gt 0) {
  [pscustomobject]@{ action = "url handed to running Chrome"; url = $Url } | ConvertTo-Json -Compress
  return
}

# fresh start: wait for the browser process and give the extension time to connect
$deadline = (Get-Date).AddSeconds($WaitSeconds)
do {
  Start-Sleep -Milliseconds 500
  $now = @(Get-ChromeMain)
} until ($now.Count -gt 0 -or (Get-Date) -gt $deadline)
if ($now.Count -eq 0) { throw "Chrome did not start within $WaitSeconds s" }
Start-Sleep -Seconds 5
[pscustomobject]@{ action = "started"; browser_pids = ($now.ProcessId -join ","); url = $Url } | ConvertTo-Json -Compress
