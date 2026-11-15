[CmdletBinding()]
param([switch]$SkipUpdate, [switch]$NoBrowser, [switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$stateDir = Join-Path $env:TEMP 'cdesktop'
$portFile = Join-Path $stateDir 'cdesktop.port'
$apiExe = 'D:\essay-related\API-YES\API-YES.exe'
$apiCli = 'D:\essay-related\API-YES\cli\apiyes.cmd'
$npx = 'D:\Download\nodejs\npx.cmd'
$mutex = New-Object System.Threading.Mutex($false, 'Local\JunboCdesktopLauncher')
$locked = $false
function Get-CdesktopPort {
    try {
        $port = [int](Get-Content -LiteralPath $portFile -Raw | ConvertFrom-Json).main_port
        if ($port -lt 1 -or $port -gt 65535) { return $null }
        $r = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$port/api/health" -TimeoutSec 2
        if ($r.StatusCode -eq 200) { return $port }
    } catch { }
    return $null
}
function Test-ApiProxy {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $task = $client.ConnectAsync('127.0.0.1', 8788)
        return ($task.Wait(700) -and $client.Connected)
    } catch { return $false } finally { $client.Dispose() }
}
try {
    try { $locked = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked = $true }
    if (-not $locked) { Write-Host '[OK] Another launch is already in progress.'; exit 0 }
    if (-not (Test-Path -LiteralPath $stateDir)) { New-Item -ItemType Directory -Path $stateDir | Out-Null }
    $lastOpen = Join-Path $stateDir 'launcher-last-open.txt'
    if (-not $CheckOnly -and (Test-Path -LiteralPath $lastOpen)) {
        if (((Get-Date) - (Get-Item -LiteralPath $lastOpen).LastWriteTime).TotalSeconds -lt 6) {
            Write-Host '[OK] Ignoring a repeated double-click.'
            exit 0
        }
    }
    $port = Get-CdesktopPort
    $apiRunning = @(Get-Process -Name 'API-YES' -ErrorAction SilentlyContinue).Count -gt 0
    if ($CheckOnly) {
        [pscustomobject]@{ cdesktopPort = $port; apiYesRunning = $apiRunning; apiProxyReady = (Test-ApiProxy); apiExeExists = (Test-Path -LiteralPath $apiExe); npxExists = (Test-Path -LiteralPath $npx); browserAction = $(if ($port) { 'Open once when requested' } else { 'Use cdesktop automatic browser opening' }) } | ConvertTo-Json
        exit 0
    }
    if (-not $apiRunning) {
        if (-not (Test-Path -LiteralPath $apiExe)) { throw "API-YES not found: $apiExe" }
        Start-Process -FilePath $apiExe -WorkingDirectory (Split-Path $apiExe) -WindowStyle Hidden | Out-Null
        Write-Host '[INFO] Starting API-YES.'
    } else { Write-Host '[OK] Reusing the running API-YES.' }
    if (-not (Test-ApiProxy)) {
        & $apiCli proxy start
        if ($LASTEXITCODE -ne 0) { throw 'Could not start the API-YES proxy.' }
    }
    $deadline = (Get-Date).AddSeconds(25)
    while (-not (Test-ApiProxy)) {
        if ((Get-Date) -gt $deadline) { throw 'API-YES proxy did not become ready on port 8788.' }
        Start-Sleep -Milliseconds 400
    }
    Write-Host '[OK] API-YES proxy is ready on 127.0.0.1:8788.'
    if (-not $port) {
        $helper = Join-Path $env:USERPROFILE '.claude\launcher\claude-startup.ps1'
        if (-not $SkipUpdate -and (Test-Path -LiteralPath $helper)) {
            & powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File $helper
        }
        # API-key providers do not require a claude.ai OAuth login.
        if (-not (Test-Path -LiteralPath $npx)) { throw "npx not found: $npx" }
        Start-Process -FilePath $env:ComSpec -ArgumentList ('/d /c ""{0}" --yes cdesktop"' -f $npx) -WorkingDirectory $env:USERPROFILE -WindowStyle Hidden -RedirectStandardOutput (Join-Path $stateDir 'launcher-server.log') -RedirectStandardError (Join-Path $stateDir 'launcher-server-error.log') | Out-Null
        $deadline = (Get-Date).AddSeconds(60)
        do {
            Start-Sleep -Milliseconds 500
            $port = Get-CdesktopPort
            if ((Get-Date) -gt $deadline) { throw "cdesktop did not become ready. See $stateDir\launcher-server-error.log" }
        } while (-not $port)
        # cdesktop itself opens the browser. Opening a URL here made two tabs.
        Write-Host '[OK] cdesktop started; using its single automatic browser tab.'
    } elseif (-not $NoBrowser) {
        Start-Process "http://127.0.0.1:$port/workspaces"
        Write-Host '[OK] Existing cdesktop opened once.'
    } else { Write-Host '[OK] Existing cdesktop is healthy; browser opening skipped.' }
    Set-Content -LiteralPath $lastOpen -Value ([DateTime]::UtcNow.ToString('o')) -Encoding ASCII
    Write-Host ('[OK] Ready. cdesktop port: ' + $port)
} catch {
    Write-Host ('[ERROR] ' + $_.Exception.Message) -ForegroundColor Red
    exit 1
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
