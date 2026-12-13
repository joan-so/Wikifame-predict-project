$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
$ppt = New-Object -ComObject PowerPoint.Application
$source = Join-Path $PSScriptRoot 'The_Dynamics_of_Fame_redisseny.pptx'
$deck = $ppt.Presentations.Open($source, $true, $false, $false)
try {
    $deck.Slides.Item(8).Export((Join-Path $PSScriptRoot 'slide8.png'), 'PNG', 1600, 900)
    $deck.Slides.Item(9).Export((Join-Path $PSScriptRoot 'slide9.png'), 'PNG', 1600, 900)
    $deck.SaveAs((Join-Path $PSScriptRoot 'The_Dynamics_of_Fame_redisseny.pdf'), 32)
    Write-Output "Rendered $($deck.Slides.Count) slides; exported slides 8 and 9 and PDF."
} finally {
    $deck.Close()
    [Runtime.InteropServices.Marshal]::ReleaseComObject($deck) | Out-Null
    [Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'The_Dynamics_of_Fame_redisseny.pdf') -Destination (Join-Path $taskRoot 'final_presentacio/The_Dynamics_of_Fame_redisseny.pdf') -Force
