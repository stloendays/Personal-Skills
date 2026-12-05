<#
.SYNOPSIS
  把用户的话转达进一个指定的 Claude Code 对话（桌面侧边栏里的会话），带着那个对话的上下文继续，并返回 Claude 的回复。

.DESCRIPTION
  给 Codex 用：用户在 Codex 里说“告诉 Claude 那个<某某>对话……”，Codex 用本脚本
  按侧边栏标题找到那个对话，在它原来的项目目录下用 `claude -p --resume` 续接一轮。

  - 查找：读桌面 App 的会话索引（%LOCALAPPDATA%\Claude-Data\*\claude-code-sessions\<账号>\<组织>\local_*.json），
    按标题关键词或会话 ID 匹配；多个匹配时列出候选并退出（退出码 2），不猜。
  - 拒绝：那个对话正被桌面 App 占用（有 claude.exe 进程带 --resume=<它的 ID>）时不投递（退出码 3），
    因为桌面进程内存里的对话不会看到外面写进去的这一轮，下次桌面回合会从旧位置分叉。
  - 转达：消息开头加【用户经 Codex 转达｜时间】，用户原话放在正文，Codex 自己的补充放在“Codex 附注”里，分开写。
  - 续接：调用 delegate-to-claude-code\ask-claude.ps1 -Resume，工作目录用该对话原来的 cwd，模型默认沿用该对话的模型。

.EXAMPLE
  # 先列出匹配的对话，不发送
  pwsh -File send-to-claude-session.ps1 -Title 水族馆 -List

.EXAMPLE
  pwsh -File send-to-claude-session.ps1 -Title 水族馆装饰 -Message '把鱼群数量减半，再截一张图给我看'

.EXAMPLE
  pwsh -File send-to-claude-session.ps1 -SessionId 70a0f396-1d8a-4a42-a6a8-c96a11ab46dd `
    -MessageFile .\relay.md -Note 'Codex 已在 main 上合并了 #42，Claude 不用再改 fish.gd' -OutFile .\reply.md
#>
[CmdletBinding()]
param(
    # 侧边栏标题里的关键词（不区分大小写的子串）。与 -SessionId 二选一。
    [string]$Title,

    # 会话 ID：local_… 桌面会话 ID，或对话记录的 UUID（cliSessionId）。
    [string]$SessionId,

    # 用户的原话。与 -MessageFile 二选一。
    [string]$Message,

    # 从文件读用户的原话（长消息、含引号或换行时用）。
    [string]$MessageFile,

    # Codex 自己的补充说明，和用户原话分开显示。
    [string]$Note,

    # 只列出匹配的对话，不发送。
    [switch]$List,

    # 匹配时也包括已归档的对话。
    [switch]$IncludeArchived,

    # 模型。默认沿用该对话上次用的模型。
    [string]$Model,

    # 传给 ask-claude.ps1 的权限模式。
    [ValidateSet("acceptEdits", "auto", "bypassPermissions", "manual", "dontAsk", "plan")]
    [string]$Permissions = "acceptEdits",

    [int]$TimeoutSec = 3600,

    # 把 Claude 的回复写到这个文件。
    [string]$OutFile,

    # 输出完整 JSON（含 session_id / 花费 / 耗时）。
    [switch]$Json
)

$ErrorActionPreference = 'Stop'

# ---- 1. 读会话索引 ----
$indexRoots = @(
    Get-ChildItem -Path "$env:LOCALAPPDATA\Claude-Data" -Directory -ErrorAction SilentlyContinue |
        ForEach-Object { Join-Path $_.FullName 'claude-code-sessions' }
    Join-Path $env:APPDATA 'Claude\claude-code-sessions'
) | Where-Object { Test-Path -LiteralPath $_ }

# 同一个会话可能经组织目录联接出现两次，按 sessionId 去重。
$seen = @{}
$sessions = foreach ($root in $indexRoots) {
    foreach ($f in Get-ChildItem -LiteralPath $root -Recurse -Filter 'local_*.json' -File -ErrorAction SilentlyContinue) {
        try { $j = Get-Content -LiteralPath $f.FullName -Raw -Encoding utf8 | ConvertFrom-Json } catch { continue }
        if (-not $j.cliSessionId -or $seen.ContainsKey($j.sessionId)) { continue }
        $seen[$j.sessionId] = $true
        [pscustomobject]@{
            title        = $j.title
            sessionId    = $j.sessionId
            cliSessionId = $j.cliSessionId
            cwd          = $j.cwd
            model        = $j.model
            archived     = [bool]$j.isArchived
            lastActivity = if ($j.lastActivityAt) { [DateTimeOffset]::FromUnixTimeMilliseconds([long]$j.lastActivityAt).LocalDateTime } else { $null }
        }
    }
}
if (-not $sessions) { throw "没有找到 Claude 桌面会话索引（查过: $($indexRoots -join '; ')）。" }

# ---- 2. 匹配 ----
if (-not $Title -and -not $SessionId) { throw "必须提供 -Title 或 -SessionId。" }
if ($SessionId) {
    $matched = @($sessions | Where-Object { $_.sessionId -eq $SessionId -or $_.cliSessionId -eq $SessionId })
} else {
    $pool = if ($IncludeArchived) { $sessions } else { $sessions | Where-Object { -not $_.archived } }
    $exact = @($pool | Where-Object { $_.title -eq $Title })
    $matched = if ($exact.Count -eq 1) { $exact } else { @($pool | Where-Object { $_.title -and $_.title.IndexOf($Title, [StringComparison]::OrdinalIgnoreCase) -ge 0 }) }
}
$matched = @($matched | Sort-Object lastActivity -Descending)

# 正被占用的对话：有 claude.exe 带 --resume=<cliSessionId>（续开的会话）或 --session-id=<cliSessionId>（新开的会话）。
$liveIds = @{}
Get-CimInstance Win32_Process -Filter "Name='claude.exe'" -ErrorAction SilentlyContinue | ForEach-Object {
    foreach ($m in [regex]::Matches([string]$_.CommandLine, '--(?:resume|session-id)[= ]"?([0-9a-fA-F-]{36})')) { $liveIds[$m.Groups[1].Value.ToLower()] = $_.ProcessId }
}
$matched | ForEach-Object { $_ | Add-Member -NotePropertyName live -NotePropertyValue $liveIds.ContainsKey($_.cliSessionId.ToLower()) }

$table = { param($rows) $rows | Format-Table -AutoSize title, live, archived, lastActivity, cwd, cliSessionId | Out-String -Width 400 }

# 拒绝类结果用 stderr + 明确退出码；Write-Error 在 Stop 模式下会抛异常，退出码就成了 1。
function Stop-With([int]$Code, [string]$Text) { [Console]::Error.WriteLine($Text); exit $Code }

if ($matched.Count -eq 0) { Stop-With 2 "没有标题或 ID 匹配 '$Title$SessionId' 的对话。" }
if ($List) { & $table $matched; exit 0 }
if ($matched.Count -gt 1) {
    Write-Host "匹配到 $($matched.Count) 个对话，请用更完整的标题或 -SessionId 指定："
    & $table $matched
    exit 2
}
$target = $matched[0]

if ($target.live) {
    Stop-With 3 ("对话「$($target.title)」正被 Claude 桌面 App 占用（进程 $($liveIds[$target.cliSessionId.ToLower()])），没有投递。" +
        "请用户在侧边栏停止或归档它后再发，或直接在 App 里把这段话发给它。")
}
if (-not (Test-Path -LiteralPath $target.cwd)) { throw "该对话的项目目录不存在: $($target.cwd)" }
$transcript = Get-ChildItem -LiteralPath "$env:USERPROFILE\.claude\projects" -Recurse -Filter "$($target.cliSessionId).jsonl" -File -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $transcript) { throw "找不到该对话的记录文件 $($target.cliSessionId).jsonl。" }

# ---- 3. 组装转达消息 ----
if ($MessageFile) {
    if (-not (Test-Path -LiteralPath $MessageFile)) { throw "MessageFile 不存在: $MessageFile" }
    $Message = Get-Content -LiteralPath $MessageFile -Raw -Encoding utf8
}
if ([string]::IsNullOrWhiteSpace($Message)) { throw "必须提供 -Message 或 -MessageFile。" }

$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm'
$body = "【用户经 Codex 转达｜$stamp】`n以下是用户的原话，请当作用户本人在这个对话里说的话来处理。这一轮不在桌面 App 里运行，侧边栏、浏览器面板、会话间消息等桌面工具不可用；回复会交给 Codex 转给用户。`n`n$($Message.Trim())"
if ($Note) { $body += "`n`n---`nCodex 附注（不是用户原话）：`n$($Note.Trim())" }

# ---- 4. 续接 ----
$ask = Join-Path $PSScriptRoot '..\..\delegate-to-claude-code\ask-claude.ps1'
if (-not (Test-Path -LiteralPath $ask)) { $ask = 'C:\Users\ASUS\.claude\skills\delegate-to-claude-code\ask-claude.ps1' }
if (-not $Model) { $Model = if ($target.model) { $target.model } else { 'opus' } }

Write-Host "[send-to-claude-session] 对话「$($target.title)」 cwd=$($target.cwd) id=$($target.cliSessionId) model=$Model"
$tmp = New-TemporaryFile
try {
    Set-Content -LiteralPath $tmp -Value $body -Encoding utf8NoBOM
    # ask-claude.ps1 报错时会抛异常；成功时不设退出码，所以只看它返回的 is_error。
    $raw = & $ask -TaskFile $tmp -Dir $target.cwd -Resume $target.cliSessionId -Model $Model -Permissions $Permissions -TimeoutSec $TimeoutSec -Json
} finally {
    Remove-Item -LiteralPath $tmp -ErrorAction SilentlyContinue
}
$o = $raw | ConvertFrom-Json
if ($o.session_id -and $o.session_id -ne $target.cliSessionId) {
    Write-Warning "续接后的会话 ID ($($o.session_id)) 与目标 ($($target.cliSessionId)) 不同，这一轮可能没有写进原对话。"
}
if ($OutFile) { Set-Content -LiteralPath $OutFile -Value $o.result -Encoding utf8 }
if ($Json) { $raw } else { $o.result }
if ($o.is_error) { exit 1 }
exit 0
