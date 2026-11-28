param(
    [ValidateSet('status','formal','resume')][string]$Mode = 'status',
    [switch]$HumanLaunch,
    [string]$ReleaseSha256
)
$ErrorActionPreference = 'Stop'
$pythonExe = 'D:/ProgramData/anaconda/envs/pytorch/python.exe'
$entry = Join-Path $PSScriptRoot 'campaign_wp17.py'
if ($Mode -ne 'status' -and (-not $HumanLaunch -or $ReleaseSha256 -notmatch '^[0-9a-f]{64}$')) {
    throw 'Researcher manual launch requires -HumanLaunch and the accepted literal -ReleaseSha256.'
}
$arguments = @('-B', $entry, '--mode', $Mode)
if ($Mode -ne 'status') { $arguments += @('--human-launch', '--release-sha256', $ReleaseSha256) }
& $pythonExe @arguments
exit $LASTEXITCODE
