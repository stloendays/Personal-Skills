# NUS 论文下载器菜单（由 NUS论文下载器.bat 启动）。
# 批处理只做 ASCII 启动器：cmd.exe 读含中文的 UTF-8 批处理会错位，界面和逻辑都放在这里。
param([string]$DropFile)

[Console]::OutputEncoding = [Text.Encoding]::UTF8
[Console]::InputEncoding = [Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
$Host.UI.RawUI.WindowTitle = "NUS 论文下载器"
$PY = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$TOOL = Join-Path $PSScriptRoot "nus_fetch.py"
$OUT = "D:\论文-AI4S\literature\pdf"

function NF { & $PY $TOOL @args }

# 把 txt/csv/bib 文件拖到 bat 上：直接批量下载其中所有 DOI
if ($DropFile) {
    NF fetch -f $DropFile -o $OUT
    Read-Host "按回车关闭"
    exit
}

$empty = 0
while ($true) {
    Write-Host ""
    Write-Host "================ NUS 论文下载器 ================"
    Write-Host "  1. 保存 / 更新 NUS 账号密码（只需一次）"
    Write-Host "  2. 登录 NUS（自动填写，MFA 在手机上确认）"
    Write-Host "  3. 检查登录状态"
    Write-Host "  4. 输入 DOI 下载"
    Write-Host "  5. 从文件批量下载（txt / csv / bib）"
    Write-Host "  6. 检索文献（OpenAlex，只列出）"
    Write-Host "  F. 检索并直接下载"
    Write-Host "  7. 半自动下载需手动的文章（你只需过人机验证，其余自动归档）"
    Write-Host "  8. 用你自己的浏览器下载，程序监视「下载」文件夹自动归档"
    Write-Host "  9. 打开保存文件夹"
    Write-Host "  E. 保存 Elsevier API key（ScienceDirect 走官方 API）"
    Write-Host "  X. 删除已保存的账号密码（需输入 YES）"
    Write-Host "  0. 退出"
    Write-Host "  保存到：$OUT"
    Write-Host "================================================"
    $c = "$(Read-Host "请选择")".Trim()
    if (-not $c) { $empty++; if ($empty -ge 3) { exit }; continue }
    $empty = 0
    switch ($c.ToUpper()) {
        "1" { NF setup }
        "2" { NF login }
        "3" { NF status }
        "4" {
            $d = Read-Host "DOI 或 doi.org 链接（多个用空格分隔）"
            if ($d) { NF fetch @($d -split '\s+' | Where-Object { $_ }) -o $OUT }
        }
        "5" {
            $f = (Read-Host "文件路径（可直接把文件拖进本窗口）").Trim('"', ' ')
            if ($f) { NF fetch -f $f -o $OUT }
        }
        "6" {
            $q = Read-Host "检索词"
            if ($q) {
                $n = Read-Host "条数（回车默认 20）"; if (-not $n) { $n = "20" }
                $save = Join-Path $PSScriptRoot "last_search_dois.txt"
                NF search $q -n $n --save $save
                Write-Host "上面的 DOI 已存入 $save，可用选项 5 批量下载。"
            }
        }
        "F" {
            $q = Read-Host "检索词"
            if ($q) {
                $n = Read-Host "下载前几条（回车默认 10）"; if (-not $n) { $n = "10" }
                NF find $q -n $n -o $OUT
            }
        }
        "7" { NF assist -o $OUT }
        "8" { NF manual -o $OUT; NF collect -o $OUT --move --watch }
        "9" { New-Item -ItemType Directory -Force $OUT | Out-Null; Start-Process explorer.exe $OUT }
        "E" { NF setup-elsevier }
        "X" {
            $y = Read-Host "确认删除保存的 NUS 账号密码？输入 YES 确认"
            if ($y -ceq "YES") { NF forget --yes }
        }
        "0" { exit }
    }
}
