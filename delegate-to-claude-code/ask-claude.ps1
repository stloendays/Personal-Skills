<#
.SYNOPSIS
  把一个任务交给本机的 Claude Code（无头模式），同步等待并返回结果。

.DESCRIPTION
  给 Claude Desktop / Fable 会话用：不需要本机已经开着 Claude Code 会话，
  这个脚本自己拉起一个，跑完就退出，结果直接打印到 stdout。

  与调用方共享 C:\Users\ASUS\.claude（CLAUDE.md、skills、memory 全部一致）。

.EXAMPLE
  .\ask-claude.ps1 "统计 D:\Research\VHCCS 下有多少个 .py 文件" -Dir "D:\Research\VHCCS"

.EXAMPLE
  # 多轮：第一轮拿到 SessionId，后续用 -Resume 接着聊
  $r = .\ask-claude.ps1 "读一下 PROJECT_STATE.md，总结当前阻塞项" -Dir "D:\Research\VHCCS" -Json | ConvertFrom-Json
  .\ask-claude.ps1 "把第二个阻塞项的修复方案写成 3 步" -Resume $r.session_id

.EXAMPLE
  # 长任务写文件，不占用调用方上下文
  .\ask-claude.ps1 -TaskFile .\task.md -Dir "D:\OneDrive - National University of Singapore\ComputeChem" -OutFile .\result.md
#>
[CmdletBinding()]
param(
    # 任务描述。与 -TaskFile 二选一。
    [Parameter(Position = 0)]
    [string]$Task,

    # 从文件读任务描述（长任务推荐，避免命令行转义问题）。
    [string]$TaskFile,

    # Claude Code 的工作目录。默认当前目录。
    [string]$Dir,

    # 模型。opus / sonnet / haiku，或完整 model id。
    [string]$Model = "opus",

    # 权限模式。acceptEdits 允许改文件但危险操作仍会被拒；
    # bypassPermissions 完全放行，只在你确认任务安全时用。
    [ValidateSet("acceptEdits", "auto", "bypassPermissions", "manual", "dontAsk", "plan")]
    [string]$Permissions = "acceptEdits",

    # 续接上一轮的 session_id，形成多轮对话。
    [string]$Resume,

    # 超时秒数。
    [int]$TimeoutSec = 3600,

    # 把结果正文写到这个文件。
    [string]$OutFile,

    # 输出完整 JSON（含 session_id / 花费 / 耗时）而不是只输出结果正文。
    [switch]$Json
)

$ErrorActionPreference = 'Stop'

# ---- 1. 任务文本 ----
if ($TaskFile) {
    if (-not (Test-Path -LiteralPath $TaskFile)) { throw "TaskFile 不存在: $TaskFile" }
    $Task = Get-Content -LiteralPath $TaskFile -Raw
}
if ([string]::IsNullOrWhiteSpace($Task)) { throw "必须提供 -Task 或 -TaskFile" }

# ---- 2. 工作目录 ----
if (-not $Dir) { $Dir = (Get-Location).Path }
if (-not (Test-Path -LiteralPath $Dir)) { throw "工作目录不存在: $Dir" }

# ---- 3. 定位 claude CLI ----
# Start-Process 起不了 .ps1，优先找真正的 exe，其次 .cmd。
$candidates = @(
    "D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe",
    "D:\Download\npm-global\claude.cmd"
)
$claude = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $claude) {
    $src = (Get-Command claude -ErrorAction SilentlyContinue).Source
    if ($src -and $src -notmatch '\.ps1$') { $claude = $src }
}
if (-not $claude) { throw "找不到可执行的 claude CLI（需要 claude.exe 或 claude.cmd）。" }

# ---- 4. 组装参数 ----
# 任务文本走 stdin，不进命令行，避免空格/引号/换行/中文被拆或被转义。
$psi = [System.Diagnostics.ProcessStartInfo]::new()
$psi.FileName = $claude
foreach ($a in @('-p', '--output-format', 'json', '--model', $Model, '--permission-mode', $Permissions)) {
    $psi.ArgumentList.Add($a)
}
if ($Resume) { $psi.ArgumentList.Add('--resume'); $psi.ArgumentList.Add($Resume) }
$psi.WorkingDirectory = (Resolve-Path -LiteralPath $Dir).Path
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$utf8 = [System.Text.UTF8Encoding]::new($false)
$psi.StandardInputEncoding = $utf8
$psi.StandardOutputEncoding = $utf8
$psi.StandardErrorEncoding = $utf8

# ---- 5. 执行 ----
$p = [System.Diagnostics.Process]::Start($psi)
$outTask = $p.StandardOutput.ReadToEndAsync()
$errTask = $p.StandardError.ReadToEndAsync()
$p.StandardInput.Write($Task)
$p.StandardInput.Close()
if (-not $p.WaitForExit($TimeoutSec * 1000)) {
    try { $p.Kill($true) } catch {}
    throw "Claude Code 超时（${TimeoutSec}s）未返回。"
}
$raw = $outTask.GetAwaiter().GetResult()
$err = $errTask.GetAwaiter().GetResult()

if ([string]::IsNullOrWhiteSpace($raw)) {
    throw "Claude Code 没有输出。stderr: $err"
}

# ---- 6. 解析 ----
try { $o = $raw | ConvertFrom-Json } catch { throw "无法解析 Claude Code 输出:`n$raw" }

if ($OutFile) { Set-Content -LiteralPath $OutFile -Value $o.result -Encoding UTF8 }

if ($Json) {
    $raw
} else {
    $o.result
}

if ($o.is_error) {
    Write-Error "Claude Code 报错结束 (subtype=$($o.subtype), api_error=$($o.api_error_status))"
    exit 1
}
