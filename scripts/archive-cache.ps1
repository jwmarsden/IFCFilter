# Archive only files managed by this script. A recent copy is always kept; a second copy is
# refreshed no more than once per seven days, so frequent rebuilds do not erase older context.
# The archive is a folder of its own (ARCHIVE\DISCIPLINE\NAME), never inside the caches' folder: the viewer
# opens every .ifcc under a folder it's given, so archived copies there would load beside the live ones.
function Save-CacheHistory([string]$Cache, [string]$ArchiveRoot, [string]$Discipline) {
    if (!(Test-Path -LiteralPath $Cache -PathType Leaf)) { return }
    $name = [IO.Path]::GetFileName($Cache)
    $dir = Join-Path (Join-Path $ArchiveRoot $Discipline) $name
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    $recent = Join-Path $dir 'recent.ifcc'
    $weekly = Join-Path $dir 'weekly.ifcc'
    $weeklyStamp = Join-Path $dir 'weekly-promoted.txt'
    $pending = Join-Path $dir ('pending-' + [guid]::NewGuid().ToString('N') + '.ifcc')
    Copy-Item -LiteralPath $Cache -Destination $pending -ErrorAction Stop
    try {
        if ((Test-Path -LiteralPath $recent -PathType Leaf) -and
            (!(Test-Path -LiteralPath $weekly -PathType Leaf) -or
             !(Test-Path -LiteralPath $weeklyStamp -PathType Leaf) -or
             ((Get-Date) - (Get-Item -LiteralPath $weeklyStamp).LastWriteTime).TotalDays -ge 7)) {
            Copy-Item -LiteralPath $recent -Destination $weekly -Force -ErrorAction Stop
            [IO.File]::WriteAllText($weeklyStamp, (Get-Date).ToString('o'))
        }
        Move-Item -LiteralPath $pending -Destination $recent -Force -ErrorAction Stop
        (Get-Item -LiteralPath $recent).LastWriteTime = Get-Date
    } finally {
        if (Test-Path -LiteralPath $pending) { Remove-Item -LiteralPath $pending -Force }
    }
}
