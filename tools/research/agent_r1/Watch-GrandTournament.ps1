param(
    [ValidateRange(1, 16)][int]$Replay = 1,
    [ValidateSet('broadcast', 'agent_a')][string]$Perspective = 'broadcast',
    [string]$Evidence = 'D:\Projects\BATTLE2-qualification\agent-r1-grand-tournament-20261129',
    [string]$Spectator = "$env:LOCALAPPDATA\Programs\Bytefray 6 Alpha\bin\bytefray-spectator\bytefray-spectator.exe"
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Spectator -PathType Leaf)) {
    throw "Bytefray Spectator was not found at $Spectator. Set -Spectator to its Alpha 2 executable."
}
$evidenceRoot = (Resolve-Path -LiteralPath $Evidence).Path
$inventory = Get-Content -Raw -LiteralPath (Join-Path $evidenceRoot 'replay_inventory.json') | ConvertFrom-Json
$entry = $inventory.replays | Where-Object { $_.number -eq $Replay }
if (-not $entry) { throw "Replay $Replay is missing from $evidenceRoot." }
$fixture = Join-Path $evidenceRoot $entry.presentation
if (-not (Test-Path -LiteralPath (Join-Path $fixture 'manifest.json') -PathType Leaf)) {
    throw "The replay manifest was not found in $fixture."
}
& $Spectator -- "--fixture=$fixture" "--perspective=$Perspective" "--speed=$($entry.speed)" --play
