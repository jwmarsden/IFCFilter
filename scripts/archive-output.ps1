param([Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Output).Path
$history = Join-Path $root 'archive'
$stamp = (Get-Date -Format 'yyyy-MM-dd_HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,8)
$destination = Join-Path $history $stamp
New-Item -ItemType Directory -Path $destination -ErrorAction Stop | Out-Null
foreach ($name in @('federate', 'parts', 'non-federate', 'manifest', 'register.csv')) {
    $source = Join-Path $root $name
    if (Test-Path -LiteralPath $source) {
        Copy-Item -LiteralPath $source -Destination (Join-Path $destination $name) -Recurse -ErrorAction Stop
    }
}
Write-Host "Archived existing filtered outputs to $destination"
