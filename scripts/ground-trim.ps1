# Ground that several disciplines model drawn as one surface: for each zone with LA, RW or CV caches, IFCViewer's
# ground_trim cuts the ground where they overlap, road pavement first, then LA's, RW's and CV's other ground, and
# the trimmed caches take the untrimmed ones' place in the caches' folder. The untrimmed ones are kept in
# Untrimmed beside it (never inside it: the viewer opens every .ifcc under the folder), and every trim starts
# from them, so ground cut away under a road that's since moved comes back.
#   ground-trim.ps1 -Output C:\Apps\IFCViewer\Caches
# regenerate-cache-progress.ps1 runs it after regenerating, with the caches it made as -Fresh.
param(
    [Parameter(Mandatory=$true)][string]$Output,
    [string[]]$Fresh = @(),  # caches just made, so untrimmed: kept in Untrimmed in place of what's there
    [string]$Untrimmed,  # unless given, Untrimmed beside -Output (in its parent)
    [string]$Exe = 'C:\Users\jwmar\Source\IFCViewer\src-tauri\target\release\examples\ground_trim.exe',
    [string]$Log
)
$ErrorActionPreference = 'Stop'
$order = @('LA', 'RW', 'CV')  # after road pavement, which is first whichever it's in
$Output = [IO.Path]::GetFullPath($Output)
if ([string]::IsNullOrWhiteSpace($Untrimmed)) { $Untrimmed = Join-Path (Split-Path -Parent $Output) 'Untrimmed' }
$Untrimmed = [IO.Path]::GetFullPath($Untrimmed)
if (($Untrimmed.TrimEnd('\') + '\').StartsWith($Output.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw "Untrimmed ($Untrimmed) can't be inside the caches' folder ($Output): the viewer would open its copies too"
}
function Write-Note([string]$text) {
    Write-Host $text
    if ($Log) { [IO.File]::AppendAllText($Log, "$text`n", [Text.UTF8Encoding]::new($false)) }
}
if (!(Test-Path -LiteralPath $Exe -PathType Leaf)) {
    Write-Note "Ground not trimmed: $Exe is missing (cargo build --release --example ground_trim in IFCViewer\src-tauri)"
    return
}

# What was just made is untrimmed
foreach ($cache in $Fresh) {
    if (!(Test-Path -LiteralPath $cache -PathType Leaf)) { continue }
    $discipline = Split-Path -Leaf (Split-Path -Parent $cache)
    if ($discipline -notin $order) { continue }
    $folder = Join-Path $Untrimmed $discipline
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
    Copy-Item -LiteralPath $cache -Destination (Join-Path $folder (Split-Path -Leaf $cache)) -Force
}

# Each zone's caches, untrimmed, by discipline; the zone is the third part of the name, as ZN1 in
# PRJ-ORG-ZN1-LA-M3D-100001.federate.ifcc. A cache with no untrimmed copy hasn't been trimmed yet, so it's
# copied as it is (ground_trim warns if it has been).
$zones = @{}
foreach ($discipline in $order) {
    $folder = Join-Path $Output $discipline
    $keep = Join-Path $Untrimmed $discipline
    if (Test-Path -LiteralPath $keep -PathType Container) {
        foreach ($copy in @(Get-ChildItem -LiteralPath $keep -Filter '*.ifcc' -File)) {
            if (!(Test-Path -LiteralPath (Join-Path $folder $copy.Name))) { Remove-Item -LiteralPath $copy.FullName }  # its cache is gone
        }
    }
    if (!(Test-Path -LiteralPath $folder -PathType Container)) { continue }
    foreach ($cache in @(Get-ChildItem -LiteralPath $folder -Filter '*.ifcc' -File | Sort-Object Name)) {
        $parts = $cache.BaseName -split '-'
        if ($parts.Count -lt 4) { continue }
        $copy = Join-Path $keep $cache.Name
        if (!(Test-Path -LiteralPath $copy)) {
            New-Item -ItemType Directory -Path $keep -Force | Out-Null
            Copy-Item -LiteralPath $cache.FullName -Destination $copy
        }
        $zone = $parts[2]
        if (!$zones.ContainsKey($zone)) { $zones[$zone] = @{} }
        if (!$zones[$zone].ContainsKey($discipline)) { $zones[$zone][$discipline] = [Collections.Generic.List[string]]::new() }
        $zones[$zone][$discipline].Add($copy)
    }
}

foreach ($zone in @($zones.Keys | Sort-Object)) {
    $work = Join-Path ([IO.Path]::GetTempPath()) ('ground-trim-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    try {
        $arguments = @($work)
        foreach ($discipline in $order) {
            if ($arguments.Count -gt 1) { $arguments += '+' }
            if ($zones[$zone].ContainsKey($discipline)) { $arguments += $zones[$zone][$discipline] }
        }
        $started = Get-Date
        $ErrorActionPreference = 'Continue'  # it reports on stderr, which Stop would take for a failure
        $said = & $Exe @arguments 2>&1 | ForEach-Object { "$_" }
        $ErrorActionPreference = 'Stop'
        if ($LASTEXITCODE -ne 0) {
            Write-Note "Ground not trimmed in ${zone}: ground_trim exited $LASTEXITCODE`n$($said -join "`n")"
            continue
        }
        if ($Log) { [IO.File]::AppendAllText($Log, ($said -join "`n") + "`n", [Text.UTF8Encoding]::new($false)) }
        foreach ($discipline in $order) {
            if (!$zones[$zone].ContainsKey($discipline)) { continue }
            foreach ($copy in $zones[$zone][$discipline]) {
                $name = Split-Path -Leaf $copy
                Move-Item -LiteralPath (Join-Path $work $name) -Destination (Join-Path (Join-Path $Output $discipline) $name) -Force
            }
        }
        $count = ($order | ForEach-Object { if ($zones[$zone].ContainsKey($_)) { $zones[$zone][$_].Count } else { 0 } } | Measure-Object -Sum).Sum
        Write-Note ("Ground trimmed in {0}: {1} caches in {2:N0} s" -f $zone, $count, ((Get-Date) - $started).TotalSeconds)
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
}
