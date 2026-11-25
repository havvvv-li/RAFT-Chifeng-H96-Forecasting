[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_.-]{1,96}$')][string] $GrantId,
    [Parameter(Mandatory)][string[]] $TrustedWriterSid
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
& (Join-Path $PSScriptRoot 'Test-R1AAcl.ps1') -GrantId $GrantId -TrustedWriterSid $TrustedWriterSid
$pythonRoot = 'D:\ProgramData\anaconda\envs\pytorch'
$oldPath = $env:PATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
try {
    $env:PATH = "$pythonRoot;$pythonRoot\Library\bin;$pythonRoot\Scripts;$oldPath"
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & (Join-Path $pythonRoot 'python.exe') (Join-Path $repo 'R1A_BATCH_ENTRY.py') --grant-id $GrantId
    if ($LASTEXITCODE -ne 0) { throw "R1-A stopped. Python exit code $LASTEXITCODE. Inspect the task receipt and invocation log." }
} finally {
    $env:PATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}

