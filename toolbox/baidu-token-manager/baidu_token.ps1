<#
百度网盘访问令牌管理（给 baidu_netdisk_* 这几个 MCP 用）。

  personal 个人用户直接授权：打开百度授权网页，复制 token 或结果网址，验证后保存。
           不需要自有应用密钥，也不提供后台自动续期；到期后重新授权。
  以下 setup / refresh 自动续期说明适用于自有应用的高级设置。

三个 MCP 都从 Windows 用户环境变量 BAIDU_NETDISK_ACCESS_TOKEN 读令牌。访问令牌 30 天过期；
百度同时给一个刷新令牌（10 年），拿它就能换新的访问令牌，不用再登录。本脚本把这件事做成全自动：

  setup    一次性：输入你百度开放平台应用的 AppKey、SecretKey（不回显），然后用“设备码”方式登录：
           脚本打开百度授权页并显示一个码，你在页面上确认授权；拿到令牌后保存，设好环境变量，
           并注册每天自动续期的计划任务。
  refresh  续期：访问令牌离过期不到 7 天（或已失效）就用刷新令牌换新的，写回环境变量。计划任务每天跑一次。
           加 -Force 立刻换。
  status   只显示过期时间和上次续期结果，不显示任何令牌。

保存：AppKey、SecretKey、刷新令牌、访问令牌都用 Windows DPAPI（ConvertFrom-SecureString）加密，
存在 %LOCALAPPDATA%\BaiduTokenRefresh\secrets.json，只有本机当前用户能解开。日志和状态文件里没有任何令牌。
换了令牌以后，已经开着的 Claude / Codex 要重启一次，新的 MCP 进程才会读到新环境变量。
#>
param(
    [Parameter(Position = 0)][ValidateSet('personal', 'setup', 'refresh', 'status')][string]$Command = 'status',
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$Dir = Join-Path $env:LOCALAPPDATA 'BaiduTokenRefresh'
$Secrets = Join-Path $Dir 'secrets.json'
$PersonalTokenFile = Join-Path $Dir 'personal_token.json'
$ModeFile = Join-Path $Dir 'active_mode.txt'
$StatusFile = Join-Path $Dir 'status.json'
$LogFile = Join-Path $Dir 'refresh.log'
$EnvName = 'BAIDU_NETDISK_ACCESS_TOKEN'
$TaskName = 'BaiduNetdiskTokenRefresh'
$RefreshBeforeDays = 7
New-Item -ItemType Directory -Force $Dir | Out-Null

function Log([string]$text) {
    $line = '{0}  {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $text
    Add-Content -LiteralPath $LogFile -Value $line -Encoding UTF8
    Write-Host $line
}

function Protect([string]$plain) { ConvertTo-SecureString $plain -AsPlainText -Force | ConvertFrom-SecureString }
function Unprotect([string]$cipher) {
    $s = ConvertTo-SecureString $cipher
    [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
}
function Plain([Security.SecureString]$s) {
    [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
}

function Save-Secrets($appKey, $secretKey, $tok) {
    $obj = [ordered]@{
        app_key       = Protect $appKey
        secret_key    = Protect $secretKey
        refresh_token = Protect $tok.refresh_token
        access_token  = Protect $tok.access_token
        expires_at    = (Get-Date).AddSeconds([int]$tok.expires_in).ToString('o')
    }
    $obj | ConvertTo-Json | Set-Content -LiteralPath $Secrets -Encoding UTF8
    [Environment]::SetEnvironmentVariable($EnvName, $tok.access_token, 'User')
    $env:BAIDU_NETDISK_ACCESS_TOKEN = $tok.access_token
    Set-Content -LiteralPath $ModeFile -Value 'developer' -Encoding ASCII
    Write-Status 'ok' $obj.expires_at
}

function Write-Status([string]$state, [string]$expires, [string]$detail = '') {
    [ordered]@{ state = $state; expires_at = $expires; checked_at = (Get-Date).ToString('o'); detail = $detail } |
        ConvertTo-Json | Set-Content -LiteralPath $StatusFile -Encoding UTF8
}

function Save-PersonalToken($parsed) {
    [ordered]@{
        access_token = Protect $parsed.token
        expires_at = $parsed.expires_at
        mode = 'personal'
        imported_at = (Get-Date).ToString('o')
    } | ConvertTo-Json | Set-Content -LiteralPath $PersonalTokenFile -Encoding UTF8
    [Environment]::SetEnvironmentVariable($EnvName, $parsed.token, 'User')
    $env:BAIDU_NETDISK_ACCESS_TOKEN = $parsed.token
    Set-Content -LiteralPath $ModeFile -Value 'personal' -Encoding ASCII
    Write-Status 'ok' $parsed.expires_at '个人直接授权；到期后重新授权，无自动刷新令牌。'
}

# 只用错误码判断令牌能不能用（不打印令牌）
function Test-Token([string]$token) {
    try {
        $r = Invoke-RestMethod -Uri ("https://pan.baidu.com/rest/2.0/xpan/nas?method=uinfo&access_token=" + [uri]::EscapeDataString($token)) -TimeoutSec 20
        return ($r.errno -eq 0)
    } catch { return $false }
}

function Register-Task {
    $ps = (Get-Command powershell.exe).Source
    $arg = "--headless `"$ps`" -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" refresh"
    $action = New-ScheduledTaskAction -Execute 'conhost.exe' -Argument $arg
    $trigger = @((New-ScheduledTaskTrigger -Daily -At 9:30), (New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME))
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Description "百度网盘访问令牌自动续期（$PSCommandPath）" -Force | Out-Null
    Log "计划任务 $TaskName 已注册：每天 9:30 和登录时各检查一次"
}

try {
switch ($Command) {
    'personal' {
        . (Join-Path $PSScriptRoot 'baidu_token_personal.ps1')
        Show-BaiduPersonalAuthorization
    }
    'setup' {
        . (Join-Path $PSScriptRoot 'baidu_token_setup_ui.ps1')
        Write-Host '首次设置将打开百度应用管理网页，请在弹出的窗口里粘贴 AppKey 和 SecretKey。'
        $credentials = Read-BaiduAppCredentials
        if ($null -eq $credentials) { Write-Host '已取消设置。'; exit 0 }
        $appKey = $credentials.AppKey
        $secretKey = $credentials.SecretKey
        $credentials = $null
        $dc = Invoke-RestMethod -Uri ("https://openapi.baidu.com/oauth/2.0/device/code?response_type=device_code&scope=basic,netdisk&client_id=" + [uri]::EscapeDataString($appKey)) -TimeoutSec 20
        if (-not $dc.device_code) { throw '没拿到设备码：AppKey 不对，或这个应用没开通网盘权限' }
        Write-Host ''
        Write-Host ("在打开的百度页面里输入这个码并确认授权：  {0}" -f $dc.user_code) -ForegroundColor Yellow
        Write-Host ("（页面没打开就手动访问：{0}）" -f $dc.verification_url)
        try {
            Set-Clipboard -Value ([string]$dc.user_code) -ErrorAction Stop
            Write-Host '授权码已复制到剪贴板，请在百度授权页直接粘贴。' -ForegroundColor Cyan
        } catch { Write-Host '未能自动复制授权码，请使用上方显示的授权码。' }
        Start-Process $dc.verification_url
        $deadline = (Get-Date).AddSeconds([int]$dc.expires_in)
        $interval = [Math]::Max([int]$dc.interval, 5)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Seconds $interval
            try {
                $tok = Invoke-RestMethod -Uri ("https://openapi.baidu.com/oauth/2.0/token?grant_type=device_token&code={0}&client_id={1}&client_secret={2}" -f $dc.device_code, [uri]::EscapeDataString($appKey), [uri]::EscapeDataString($secretKey)) -TimeoutSec 20

            } catch {
                # 此处只处理授权请求失败；保存和注册任务的错误交给外层处理。
                continue
            }
            if ($tok.access_token) {
                Save-Secrets $appKey $secretKey $tok
                Log ('登录成功，访问令牌有效到 {0}' -f (Get-Date).AddSeconds([int]$tok.expires_in).ToString('yyyy-MM-dd HH:mm'))
                Register-Task
                Write-Host '完成。完全退出并重新打开 Claude / Codex，让新的 MCP 进程读取令牌。' -ForegroundColor Green
                exit 0
            }
        }
        throw '等确认超时了，重新运行 setup'
    }
    'refresh' {
        $activeMode = if (Test-Path $ModeFile) { (Get-Content -LiteralPath $ModeFile -Raw).Trim() } else { '' }
        if ((Test-Path $PersonalTokenFile) -and $activeMode -ne 'developer') {
            $personal = Get-Content -LiteralPath $PersonalTokenFile -Raw | ConvertFrom-Json
            $current = Unprotect $personal.access_token
            if (Test-Token $current) {
                [Environment]::SetEnvironmentVariable($EnvName, $current, 'User')
                Write-Status 'ok' $personal.expires_at '个人授权 token 验证通过。'
                Log '当前个人授权 token 可用。需要重新获取时，请在菜单选择 2。'
                exit 0
            }
            Write-Status 'reauthorize' $personal.expires_at '验证未通过，请在菜单选择 2 重新授权。'
            Log '个人授权 token 验证未通过；请检查网络，或在菜单选择 2 重新授权。'
            exit 2
        }
        if (-not (Test-Path $Secrets)) { Write-Status 'not_setup' ''; Log '还没做过 setup'; exit 2 }
        $s = Get-Content -LiteralPath $Secrets -Raw | ConvertFrom-Json
        $expires = [datetime]::Parse($s.expires_at)
        $current = Unprotect $s.access_token
        $due = $Force -or ($expires - (Get-Date)).TotalDays -lt $RefreshBeforeDays -or -not (Test-Token $current)
        if (-not $due) {
            # 环境变量被别的东西改掉了就补回去
            if ([Environment]::GetEnvironmentVariable($EnvName, 'User') -ne $current) { [Environment]::SetEnvironmentVariable($EnvName, $current, 'User') }
            Write-Status 'ok' $s.expires_at '还没到续期时间'
            Log ('不用续期，有效到 {0}' -f $expires.ToString('yyyy-MM-dd HH:mm'))
            exit 0
        }
        $appKey = Unprotect $s.app_key
        $secretKey = Unprotect $s.secret_key
        try {
            $tok = Invoke-RestMethod -Uri ("https://openapi.baidu.com/oauth/2.0/token?grant_type=refresh_token&refresh_token={0}&client_id={1}&client_secret={2}" -f [uri]::EscapeDataString((Unprotect $s.refresh_token)), [uri]::EscapeDataString($appKey), [uri]::EscapeDataString($secretKey)) -TimeoutSec 30
        } catch {
            Write-Status 'failed' $s.expires_at '刷新失败：网络不通，或刷新令牌已失效（要重新 setup）'
            Log '刷新失败：网络不通，或刷新令牌已失效（要重新 setup）'
            exit 1
        }
        if (-not $tok.access_token) { Write-Status 'failed' $s.expires_at '刷新没返回令牌，要重新 setup'; Log '刷新没返回令牌，要重新 setup'; exit 1 }
        Save-Secrets $appKey $secretKey $tok
        Log ('已续期，新令牌有效到 {0}' -f (Get-Date).AddSeconds([int]$tok.expires_in).ToString('yyyy-MM-dd HH:mm'))
    }
    'status' {
        if (Test-Path $StatusFile) { Get-Content -LiteralPath $StatusFile -Raw } else { '还没做过 setup' }
        if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) { "计划任务 $TaskName 已注册" } else { "计划任务 $TaskName 未注册" }
    }
}

} catch {
    # 不输出异常原文：网络异常可能带有包含密钥的请求地址。
    $where = $_.InvocationInfo.ScriptLineNumber
    $kind = $_.Exception.GetType().Name
    $detail = "操作 $Command 失败（第 $where 行，$kind）。请检查网络、输入内容和任务计划程序权限。"
    Write-Status 'failed' '' $detail
    Log $detail
    exit 1
}
