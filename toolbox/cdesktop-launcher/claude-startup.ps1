<#
.SYNOPSIS
    Pre-launch step for the Claude Code shortcuts: auto-update the CLI, then
    print the version and the model lineup the installed build actually knows.

.NOTES
    ASCII output only, so it renders correctly in cmd.exe on any code page.
    Written to run on both Windows PowerShell 5.1 and PowerShell 7.
#>
[CmdletBinding()]
param(
    [switch]$NoUpdate,          # skip the update check entirely
    [switch]$RefreshCatalog     # rescan the binary even if a cache exists
)

$ErrorActionPreference = 'Continue'

function Write-Line([string]$Label, [string]$Value) {
    Write-Host ('  {0,-16}{1}' -f $Label, $Value)
}

# --- locate the CLI -------------------------------------------------------
function Resolve-ClaudeCmd {
    $preferred = 'D:\Download\npm-global\claude.cmd'
    if (Test-Path -LiteralPath $preferred) { return $preferred }
    $c = Get-Command claude -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    return $null
}

function Get-ClaudeVersion([string]$Cmd) {
    try {
        $raw = (& $Cmd --version 2>$null | Out-String)
        $m = [regex]::Match($raw, '[0-9]+\.[0-9]+\.[0-9]+')
        if ($m.Success) { return $m.Value }
    } catch { }
    return $null
}

# --- model catalog --------------------------------------------------------
# The CLI ships as one large native binary and has no "list models" command,
# so the ids are read out of the build itself and cached per version.
function Get-ModelCatalog {
    param([string]$Version, [switch]$Refresh)

    $cacheDir = Join-Path $env:USERPROFILE '.claude\launcher'
    $cache    = Join-Path $cacheDir ('model-catalog.{0}.txt' -f $Version)

    if (-not $Refresh -and (Test-Path -LiteralPath $cache)) {
        return @(Get-Content -LiteralPath $cache)
    }

    $bin = 'D:\Download\npm-global\node_modules\@anthropic-ai\claude-code\bin\claude.exe'
    if (-not (Test-Path -LiteralPath $bin)) { return @() }

    $ids = New-Object 'System.Collections.Generic.HashSet[string]'
    $re  = [regex]'claude-(?:opus|sonnet|haiku|fable)-[0-9]+(?:-[0-9]+)?(?:-[0-9]{8})?'
    $enc = [System.Text.Encoding]::GetEncoding(28591)   # ISO-8859-1: present on 5.1 and 7
    $fs  = $null
    try {
        $fs   = [System.IO.File]::OpenRead($bin)
        $size = 8MB
        $buf  = New-Object byte[] $size
        $tail = ''
        while (($n = $fs.Read($buf, 0, $size)) -gt 0) {
            $chunk = $enc.GetString($buf, 0, $n)
            foreach ($m in $re.Matches($tail + $chunk)) { [void]$ids.Add($m.Value) }
            if ($chunk.Length -ge 64) { $tail = $chunk.Substring($chunk.Length - 64) } else { $tail = $chunk }
        }
    } catch {
        return @()
    } finally {
        if ($fs) { $fs.Dispose() }
    }

    $list = @($ids) | Sort-Object
    if (-not (Test-Path -LiteralPath $cacheDir)) {
        New-Item -ItemType Directory -Path $cacheDir -Force | Out-Null
    }
    Get-ChildItem -LiteralPath $cacheDir -Filter 'model-catalog.*.txt' -ErrorAction SilentlyContinue |
        Remove-Item -Force -ErrorAction SilentlyContinue
    Set-Content -LiteralPath $cache -Value $list -Encoding ASCII
    return $list
}

# Newest id per family. Dated pins (ending in an 8-digit date) are skipped:
# they name the same model as the undated alias.
function Get-NewestPerFamily([string[]]$Ids) {
    $best = [ordered]@{}
    foreach ($id in $Ids) {
        # 1-2 digit parts only, so a dated pin such as claude-opus-4-20250514
        # cannot masquerade as a very high minor version.
        $m = [regex]::Match($id, '^claude-(opus|sonnet|haiku|fable)-([0-9]{1,2})(?:-([0-9]{1,2}))?$')
        if (-not $m.Success) { continue }
        $family = $m.Groups[1].Value
        $major  = [int]$m.Groups[2].Value
        $minor  = 0
        if ($m.Groups[3].Success) { $minor = [int]$m.Groups[3].Value }
        $rank = $major * 1000 + $minor
        if (-not $best.Contains($family) -or $rank -gt $best[$family].Rank) {
            $best[$family] = [pscustomobject]@{ Id = $id; Rank = $rank }
        }
    }
    return $best
}

# --- configured default model --------------------------------------------
function Get-ConfiguredModel {
    $configDir = $env:CLAUDE_CONFIG_DIR
    if (-not $configDir) { $configDir = Join-Path $env:USERPROFILE '.claude' }

    $candidates = @(
        [pscustomobject]@{ Scope = 'managed'; Path = 'C:\Program Files\ClaudeCode\managed-settings.json' },
        [pscustomobject]@{ Scope = 'user';    Path = (Join-Path $configDir 'settings.json') }
    )
    foreach ($c in $candidates) {
        if (-not (Test-Path -LiteralPath $c.Path)) { continue }
        try {
            $j = Get-Content -Raw -LiteralPath $c.Path | ConvertFrom-Json
        } catch {
            continue
        }
        if ($j -and ($j.PSObject.Properties.Name -contains 'model') -and $j.model) {
            return [pscustomobject]@{ Model = $j.model; Scope = $c.Scope; Path = $c.Path }
        }
    }
    return [pscustomobject]@{ Model = $null; Scope = $null; Path = (Join-Path $configDir 'settings.json') }
}

# ==========================================================================
Write-Host ''
Write-Host '======================================================'
Write-Host '       Claude Code  -  update and model check'
Write-Host '======================================================'

$claude = Resolve-ClaudeCmd
if (-not $claude) {
    Write-Host '  [WARN] Claude CLI not found. Skipping update and model check.'
    Write-Host ''
    exit 0
}

$before = Get-ClaudeVersion $claude
$after  = $before

if ($NoUpdate) {
    Write-Host '  [SKIP] Update check disabled for this launch.'
} else {
    Write-Host '  [INFO] Checking for a newer Claude Code (a large update can take a minute)...'
    try {
        $out   = (& $claude update 2>&1 | Out-String)
        $after = Get-ClaudeVersion $claude
        if ($after -and $before -and ($after -ne $before)) {
            Write-Host ('  [OK]   Updated {0} -> {1}' -f $before, $after)
        } elseif ($out -match 'up to date|latest version|No update') {
            Write-Host '  [OK]   Already on the latest version.'
        } else {
            Write-Host '  [OK]   Update check finished.'
        }
    } catch {
        Write-Host '  [WARN] Update check failed. Continuing with the installed version.'
    }
}

if (-not $after) { $after = 'unknown' }
Write-Host ''
Write-Line 'CLI version' $after

$catalog = Get-ModelCatalog -Version $after -Refresh:$RefreshCatalog
$cfg     = Get-ConfiguredModel

if ($cfg.Model) {
    Write-Line 'Default model' ('{0}   (from {1} settings)' -f $cfg.Model, $cfg.Scope)
} else {
    Write-Line 'Default model' ('not set - the /model picker decides   ({0})' -f $cfg.Path)
}

if ($catalog.Count -gt 0) {
    $newest = Get-NewestPerFamily $catalog
    Write-Host ''
    Write-Host '  Newest per family in this build:'
    foreach ($family in $newest.Keys) {
        $mark = ' '
        if ($cfg.Model -and $cfg.Model -eq $newest[$family].Id) { $mark = '*' }
        Write-Host ('   {0} {1,-8} {2}' -f $mark, $family, $newest[$family].Id)
    }

    if ($cfg.Model) {
        $m = [regex]::Match($cfg.Model, '^claude-(opus|sonnet|haiku|fable)-')
        if ($m.Success) {
            $fam = $m.Groups[1].Value
            if ($newest.Contains($fam) -and ($cfg.Model -ne $newest[$fam].Id)) {
                Write-Host ''
                Write-Host ('  [NOTE] Default {0} is not the newest {1} in this build ({2}).' -f $cfg.Model, $fam, $newest[$fam].Id)
                Write-Host '         Change it with /model in a session, or edit the settings file above.'
            }
        }
    }
} else {
    Write-Host '  [WARN] Could not read the model list from the installed build.'
}

Write-Host ''
Write-Host '  A /model pick inside a session still overrides the default above.'
Write-Host ''
exit 0
