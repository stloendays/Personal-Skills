[CmdletBinding()]
param([string]$LauncherDirectory = (Join-Path $env:USERPROFILE '.claude\launcher'),
      [string]$DesktopDirectory = [Environment]::GetFolderPath('Desktop'))
$ErrorActionPreference = 'Stop'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
New-Item -ItemType Directory -Force -Path $LauncherDirectory, $DesktopDirectory | Out-Null
foreach ($name in @('cdesktop-startup.ps1', 'claude-startup.ps1', 'cdesktop-claude.cjs')) {
    $target = Join-Path $LauncherDirectory $name
    if (Test-Path -LiteralPath $target) { Copy-Item -LiteralPath $target -Destination "$target.bak-$stamp" }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $target
}
$entry = Join-Path $DesktopDirectory 'start-cdesktop.bat'
if (Test-Path -LiteralPath $entry) { Copy-Item -LiteralPath $entry -Destination "$entry.bak-$stamp" }
$text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'start-cdesktop.bat'))
$text = $text.Replace('%USERPROFILE%\.claude\launcher\cdesktop-startup.ps1', (Join-Path $LauncherDirectory 'cdesktop-startup.ps1'))
[IO.File]::WriteAllText($entry, $text, [Text.Encoding]::Default)
Write-Host "Installed launcher: $entry"
