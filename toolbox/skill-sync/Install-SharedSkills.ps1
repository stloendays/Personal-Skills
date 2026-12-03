[CmdletBinding()]
param([switch]$Apply)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$manifest = Get-Content -LiteralPath (Join-Path $repo 'SHARED_SKILLS.json') -Raw | ConvertFrom-Json
$profileHome = [Environment]::GetFolderPath('UserProfile')
$roots = @{
    codex = Join-Path $profileHome '.codex/skills'
    claude = Join-Path $profileHome '.claude/skills'
    agents = Join-Path $profileHome '.agents/skills'
}

function Get-JunctionTarget($Folder) {
    if ($Folder -and $Folder.LinkType -eq 'Junction') {
        return [IO.Path]::GetFullPath([string]$Folder.Target).TrimEnd('\')
    }
}

$plan = foreach ($package in (@($manifest.packages) + @($manifest.compatibility_aliases))) {
    if ($package.folder -notmatch '^[A-Za-z0-9][A-Za-z0-9-]*$') {
        throw "Invalid repository skill directory: $($package.folder)"
    }
    $target = (Resolve-Path -LiteralPath (Join-Path $repo $package.folder)).Path
    if (-not $target.StartsWith($repo.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase) -or
        -not (Test-Path -LiteralPath (Join-Path $target 'SKILL.md') -PathType Leaf)) {
        throw "Unusable canonical package: $target"
    }
    foreach ($alias in $package.install.PSObject.Properties) {
        if (-not $roots.ContainsKey($alias.Name) -or $alias.Value -notmatch '^[A-Za-z0-9][A-Za-z0-9-]*$') {
            throw "Invalid profile alias for $($package.folder)"
        }
        $profile = [IO.Path]::GetFullPath($roots[$alias.Name])
        $entry = [IO.Path]::GetFullPath((Join-Path $profile $alias.Value))
        if ((Split-Path -Parent $entry) -ine $profile) { throw "Alias escaped setup scope: $entry" }
        $existing = Get-Item -LiteralPath $entry -Force -ErrorAction SilentlyContinue
        $state = if ((Get-JunctionTarget $existing) -ieq $target.TrimEnd('\')) {
            'already shared'
        } elseif ($existing) {
            if (-not $existing.PSIsContainer) { throw "Skill path is occupied by a file: $entry" }
            'archive and link'
        } else {
            'link'
        }
        [pscustomobject]@{ profile = $alias.Name; profilePath = $profile; entry = $entry; target = $target; state = $state }
    }
}

if (@($plan | Group-Object entry | Where-Object Count -gt 1).Count) { throw 'An install path is declared twice.' }
if (-not $Apply) {
    $plan | Group-Object profile,state | Select-Object Name,Count
    return
}

# The backup stays on the same volume as the profile, so moving a directory
# preserves both regular files and any legacy junction without following it.
$backup = Join-Path $profileHome ('.ai-shared\skill-install-backups\' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$journal = Join-Path $backup 'install-journal.jsonl'
foreach ($step in $plan) {
    if ($step.state -eq 'already shared') { continue }
    New-Item -ItemType Directory -Path $step.profilePath -Force | Out-Null
    $retired = $null
    if ($step.state -eq 'archive and link') {
        $old = Get-Item -LiteralPath $step.entry -Force
        $bucket = Join-Path $backup $step.profile
        New-Item -ItemType Directory -Path $bucket -Force | Out-Null
        $retired = [IO.Path]::GetFullPath((Join-Path $bucket $old.Name))
        if (-not $retired.StartsWith($backup.TrimEnd('\') + '\',[StringComparison]::OrdinalIgnoreCase)) {
            throw "Backup escaped setup scope: $retired"
        }
        if ($old.FullName -ine $step.entry -or (Test-Path -LiteralPath $retired)) {
            throw "Unexpected install source or backup for $($step.entry)"
        }
        [IO.Directory]::Move($step.entry, $retired)
    }
    try {
        New-Item -ItemType Junction -Path $step.entry -Target $step.target | Out-Null
        $installed = Get-Item -LiteralPath $step.entry -Force
        if ((Get-JunctionTarget $installed) -ine $step.target.TrimEnd('\') -or
            -not (Test-Path -LiteralPath (Join-Path $step.entry 'SKILL.md') -PathType Leaf)) {
            throw "Link verification failed for $($step.entry)"
        }
    } catch {
        $failed = Get-Item -LiteralPath $step.entry -Force -ErrorAction SilentlyContinue
        if ($failed -and $failed.LinkType -eq 'Junction') { [IO.Directory]::Delete($step.entry) }
        if ($retired) { [IO.Directory]::Move($retired, $step.entry) }
        throw
    }
    [pscustomobject]@{ entry = $step.entry; canonical = $step.target; backup = $retired } |
        ConvertTo-Json -Compress | Add-Content -LiteralPath $journal -Encoding utf8
}
[pscustomobject]@{ packages = @($manifest.packages).Count; links = @($plan).Count; backup = $backup } | ConvertTo-Json -Compress
