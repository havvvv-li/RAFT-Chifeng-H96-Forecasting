[CmdletBinding()]
param([switch] $Preflight)
$ErrorActionPreference = 'Stop'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if ($identity.Name -ine 'ZAOLI\fudih' -or
    $identity.User.Value -ne 'S-1-5-21-3037486414-865036435-489220888-1001' -or
    $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Use the ordinary non-elevated ZAOLI\fudih Windows PowerShell.'
}
$root = Split-Path -Parent $PSScriptRoot
$pythonRoot = 'D:\ProgramData\anaconda\envs\pytorch'
$entry = Join-Path $root 'LOCAL_R1A_BATCH_ENTRY.py'
$oldPath = $env:PATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
try {
    $env:PATH = "$pythonRoot;$pythonRoot\Library\bin;$pythonRoot\Scripts;$oldPath"
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $arguments = @($entry)
    if ($Preflight) { $arguments += '--preflight' }
    & (Join-Path $pythonRoot 'python.exe') @arguments
    if ($LASTEXITCODE -ne 0) { throw "LOCAL_RESEARCH_R1A stopped with exit code $LASTEXITCODE." }
} finally {
    $env:PATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}

