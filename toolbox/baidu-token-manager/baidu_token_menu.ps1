# 中文界面由带 UTF-8 BOM 的 PowerShell 脚本负责，BAT 只保留 ASCII。
$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
$OutputEncoding = [Console]::OutputEncoding
$Host.UI.RawUI.WindowTitle = '百度网盘 Token 管理'
$engine = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$script = Join-Path $PSScriptRoot 'baidu_token.ps1'
while ($true) {
    Write-Host ''
    Write-Host '百度网盘 Token 管理' -ForegroundColor Cyan
    Write-Host '1. 查看续期配置状态'
    Write-Host '2. 直接获取 Token（打开个人授权网页，不需要应用密钥）'
    Write-Host '3. 检查当前 Token 是否可用'
    Write-Host '4. 重新打开个人授权网页'
    Write-Host '5. 高级：自有应用自动续期设置（需要 AppKey / SecretKey）'
    Write-Host '0. 退出'
    $selection = Read-Host '请输入数字，然后按回车'
    if ($selection -eq '0') { exit 0 }
    $action = switch ($selection) {
        '1' { 'status' }
        '2' { 'personal' }
        '3' { 'refresh' }
        '4' { 'personal' }
        '5' { 'setup' }
        default { $null }
    }
    if (-not $action) { Write-Host '请输入 0 到 5 之间的数字。' -ForegroundColor Yellow; continue }
    $params = @('-NoProfile', '-STA', '-ExecutionPolicy', 'Bypass', '-File', $script, $action)
    & $engine @params
    if ($LASTEXITCODE -ne 0) {
        Write-Host ('操作未完成，退出码：{0}。尚未设置时，请选择 2。' -f $LASTEXITCODE) -ForegroundColor Yellow
    }
    [void](Read-Host '按回车返回菜单')
}
