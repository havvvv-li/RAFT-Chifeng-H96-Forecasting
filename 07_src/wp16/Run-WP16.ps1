[CmdletBinding()]
param(
    [ValidateSet('preflight','formal','resume','status','stop')]
    [string]$Mode = 'preflight',
    [switch]$HumanLaunch
)
$ErrorActionPreference = 'Stop'
$python = 'D:\ProgramData\anaconda\envs\pytorch\python.exe'
$env:PATH = 'D:\ProgramData\anaconda\envs\pytorch;D:\ProgramData\anaconda\envs\pytorch\Library\bin;' + $env:PATH
if ($Mode -in @('formal','resume') -and -not $HumanLaunch) {
    throw 'HUMAN_RUN_REQUIRED. Formal launch additionally requires resolved protocol gates.'
}
$arguments = @('-B', (Join-Path $PSScriptRoot 'prepare.py'), '--mode', $Mode)
if ($HumanLaunch) { $arguments += '--human-launch' }
& $python @arguments
exit $LASTEXITCODE
