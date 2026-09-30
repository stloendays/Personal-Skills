<#
.SYNOPSIS
    Export a PowerPoint/WPS presentation to per-slide PNG images, or to PDF,
    by driving WPS Presentation (Kwpp.Application) through COM.

.DESCRIPTION
    WPS Office 12 is installed at D:\WPS Office\...\office6\wps.exe and
    registers the automation ProgID "Kwpp.Application". This script opens a
    deck read-only in a hidden window, exports every slide, then closes the
    presentation and quits the application.

    Nothing is written back to the source file.

.PARAMETER Path
    The .pptx / .ppt / .pptm file to export. Required.

.PARAMETER OutDir
    Where the images go. Defaults to "<deck name>_slides" beside the deck.
    Existing slide-*.png files in that folder are removed first so a stale
    render from an earlier run cannot be mistaken for the current one.

.PARAMETER Format
    png (default) or pdf.

.PARAMETER Width
    Pixel width for PNG export. Default 1600. Height follows the slide aspect.

.EXAMPLE
    .\Export-Slides.ps1 -Path .\deck.pptx
    .\Export-Slides.ps1 -Path .\deck.pptx -OutDir C:\tmp\shots -Width 2000
    .\Export-Slides.ps1 -Path .\deck.pptx -Format pdf
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Path,
    [string]$OutDir,
    [ValidateSet('png', 'pdf')][string]$Format = 'png',
    [int]$Width = 1600
)

$ErrorActionPreference = 'Stop'

$deck = (Resolve-Path -LiteralPath $Path).Path
if (-not (Test-Path -LiteralPath $deck -PathType Leaf)) {
    throw "Not a file: $deck"
}

if (-not $OutDir) {
    $base = [IO.Path]::GetFileNameWithoutExtension($deck)
    $OutDir = Join-Path ([IO.Path]::GetDirectoryName($deck)) "${base}_slides"
}
if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
}
$OutDir = (Resolve-Path -LiteralPath $OutDir).Path

# Clear previous renders so a stale image can never be read as current.
Get-ChildItem -LiteralPath $OutDir -Filter 'slide-*.png' -ErrorAction SilentlyContinue |
    Remove-Item -Force -ErrorAction SilentlyContinue

$app = $null
$pres = $null
try {
    $app = New-Object -ComObject Kwpp.Application
    # WPS ignores Visible=0 on some builds; keep the window minimised instead.
    try { $app.Visible = $false } catch { }

    # Open(FileName, ReadOnly, Untitled, WithWindow)
    $pres = $app.Presentations.Open($deck, $true, $false, $false)

    if ($Format -eq 'pdf') {
        $pdf = Join-Path $OutDir ([IO.Path]::GetFileNameWithoutExtension($deck) + '.pdf')
        # 2 = ppFixedFormatTypePDF
        $pres.ExportAsFixedFormat($pdf, 2)
        Write-Output "wrote $pdf"
    }
    else {
        # Slide geometry is in points (72 pt = 1 inch); keep the aspect ratio.
        $w = [int]$Width
        $h = [int][Math]::Round($Width * $pres.PageSetup.SlideHeight / $pres.PageSetup.SlideWidth)
        $n = $pres.Slides.Count
        $pad = ([string]$n).Length
        for ($i = 1; $i -le $n; $i++) {
            $name = 'slide-' + ([string]$i).PadLeft($pad, '0') + '.png'
            $out = Join-Path $OutDir $name
            $pres.Slides.Item($i).Export($out, 'PNG', $w, $h)
            Write-Output "wrote $out"
        }
        Write-Output "$n slide(s) at ${w}x${h} px -> $OutDir"
    }
}
finally {
    if ($pres) {
        try { $pres.Close() } catch { }
        try { [Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null } catch { }
    }
    if ($app) {
        try { $app.Quit() } catch { }
        try { [Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null } catch { }
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
