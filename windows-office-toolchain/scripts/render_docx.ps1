# render.ps1 — open a .docx in WPS via COM, update TOC/fields, save, export PDF.
# Usage: pwsh tools/render.ps1 -Docx <path.docx> [-Pdf <path.pdf>]
param(
  [Parameter(Mandatory = $true)][string]$Docx,
  [string]$Pdf
)
$Docx = (Resolve-Path $Docx).Path
if (-not $Pdf) { $Pdf = [System.IO.Path]::ChangeExtension($Docx, ".pdf") }
$app = $null
try {
  $app = New-Object -ComObject "KWps.Application"
  $app.Visible = $false
  $doc = $app.Documents.Open($Docx)
  try { $doc.Fields.Update() | Out-Null } catch { Write-Host "Fields.Update: $($_.Exception.Message)" }
  try { for ($i = 1; $i -le $doc.TablesOfContents.Count; $i++) { $doc.TablesOfContents.Item($i).Update() } } catch { Write-Host "TOC update: $($_.Exception.Message)" }
  $doc.Save()
  $doc.ExportAsFixedFormat($Pdf, 17)   # 17 = wdExportFormatPDF
  $pages = $doc.ComputeStatistics(2)    # 2 = wdStatisticPages
  $words = $doc.ComputeStatistics(0)    # 0 = wdStatisticWords
  $doc.Close($false)
  Write-Host ("OK pages={0} words={1} pdf={2}" -f $pages, $words, $Pdf)
} finally {
  if ($app) { $app.Quit() }
}
