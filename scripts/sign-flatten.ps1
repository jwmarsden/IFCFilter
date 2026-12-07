# Signs drawn as one face and one back: IFCViewer's sign_flatten makes each sign's plate, border, legend and their
# backs, flat pieces a fraction of a millimetre apart that flicker, one mesh with what's seen from the front and a
# grey back plate, and the flattened caches take the others' place. A cache flattened already is left as it is.
#   sign-flatten.ps1 -Caches C:\Apps\IFCViewer\Caches\GD\PRJ-ORG-ZN1-GD-M3D-100021.federate.ifcc ...
#   sign-flatten.ps1 -Output C:\Apps\IFCViewer\Caches      every cache in the disciplines' folders
# regenerate-cache-progress.ps1 runs it after regenerating, with the caches it made as -Caches.
param(
    [string[]]$Caches = @(),
    [string]$Output,
    [string[]]$Disciplines = @('GD'),  # where the signs are
    [string]$Exe = 'C:\Users\jwmar\Source\IFCViewer\src-tauri\target\release\examples\sign_flatten.exe',
    [string]$Log
)
$ErrorActionPreference = 'Stop'
function Write-Note([string]$text) {
    Write-Host $text
    if ($Log) { [IO.File]::AppendAllText($Log, "$text`n", [Text.UTF8Encoding]::new($false)) }
}
if (!(Test-Path -LiteralPath $Exe -PathType Leaf)) {
    Write-Note "Signs not flattened: $Exe is missing (cargo build --release --example sign_flatten in IFCViewer\src-tauri)"
    return
}
if ($Output) {
    foreach ($discipline in $Disciplines) {
        $folder = Join-Path $Output $discipline
        if (Test-Path -LiteralPath $folder -PathType Container) { $Caches += @(Get-ChildItem -LiteralPath $folder -Filter '*.ifcc' -File | ForEach-Object { $_.FullName }) }
    }
}
$Caches = @($Caches | Where-Object { (Test-Path -LiteralPath $_ -PathType Leaf) -and ((Split-Path -Leaf (Split-Path -Parent $_)) -in $Disciplines) } | Sort-Object -Unique)
if (!$Caches.Count) { return }

$work = Join-Path ([IO.Path]::GetTempPath()) ('sign-flatten-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
try {
    $started = Get-Date
    $flattened = 0
    foreach ($cache in $Caches) {
        $name = Split-Path -Leaf $cache
        $ErrorActionPreference = 'Continue'  # it reports on stderr, which Stop would take for a failure
        $said = & $Exe $work $cache 2>&1 | ForEach-Object { "$_" }
        $ErrorActionPreference = 'Stop'
        if ($Log) { [IO.File]::AppendAllText($Log, ($said -join "`n") + "`n", [Text.UTF8Encoding]::new($false)) }
        $made = Join-Path $work $name
        if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $made)) {
            Write-Note "Signs not flattened in ${name}: sign_flatten exited $LASTEXITCODE`n$($said -join "`n")"
            continue
        }
        Move-Item -LiteralPath $made -Destination $cache -Force
        $flattened++
    }
    Write-Note ("Signs flattened: {0} caches in {1:N0} s" -f $flattened, ((Get-Date) - $started).TotalSeconds)
} finally {
    Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
}
