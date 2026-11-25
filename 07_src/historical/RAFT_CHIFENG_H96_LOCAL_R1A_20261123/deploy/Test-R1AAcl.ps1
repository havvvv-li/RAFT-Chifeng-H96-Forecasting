[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_.-]{1,96}$')][string] $GrantId,
    [Parameter(Mandatory)][string[]] $TrustedWriterSid
)
$ErrorActionPreference = 'Stop'
$base = 'D:\ProgramData\RAFT-Chifeng-H96'
$release = Split-Path -Parent $PSScriptRoot
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$runner = $identity.User.Value
$principal = [System.Security.Principal.WindowsPrincipal]::new($identity)
$releases = Join-Path $base 'releases'
if ($release -ine (Join-Path $releases 'WP8.2')) { throw 'Use the protected releases\WP8.2 directory.' }
$sidType = [System.Security.Principal.SecurityIdentifier]
$admins = @('S-1-5-18','S-1-5-32-544') + @($TrustedWriterSid | ForEach-Object {
    [System.Security.Principal.SecurityIdentifier]::new($_).Value
})
if ($runner -in $admins -or $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Use a separate non-administrator training account.' }
$writeMask = [System.Security.AccessControl.FileSystemRights] 'Write,Delete,DeleteSubdirectoriesAndFiles,ChangePermissions,TakeOwnership'
function Confirm-Acl([string] $Path, [string[]] $Allowed) {
    $item = Get-Item -Force -LiteralPath $Path
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $Path" }
    $acl = Get-Acl -LiteralPath $Path
    if ($acl.GetOwner($sidType).Value -notin $Allowed) { throw "Unapproved owner: $Path" }
    foreach ($ace in $acl.GetAccessRules($true, $true, $sidType)) {
        if ($ace.AccessControlType -eq 'Allow' -and ($ace.FileSystemRights -band $writeMask) -and
            $ace.IdentityReference.Value -notin $Allowed) {
            throw "Unapproved writer $($ace.IdentityReference.Value): $Path"
        }
    }
}
$grants = Join-Path $base 'grants'
$policy = Join-Path $base 'trusted-deployment-v1.json'
$grant = Join-Path $grants "grant-$GrantId.json"
foreach ($path in @($base, $grants, $policy, $grant, $releases, $release)) { Confirm-Acl $path $admins }
$releaseItems = @(Get-ChildItem -LiteralPath $release -Recurse -Force)
foreach ($item in $releaseItems) { Confirm-Acl $item.FullName $admins }
Confirm-Acl (Join-Path $base 'runs') ($admins + $runner)
Write-Output 'ACL precheck passed for protected release, signing metadata and runs root.'

