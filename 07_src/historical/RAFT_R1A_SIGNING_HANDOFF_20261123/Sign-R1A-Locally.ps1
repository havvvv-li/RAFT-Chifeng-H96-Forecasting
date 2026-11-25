[CmdletBinding()]
param([string] $ReleaseZip = 'D:\codex code\RAFT_CHIFENG_H96_WP8_2_R1A_RELEASE_20261123.zip')
$ErrorActionPreference = 'Stop'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
if (-not [Environment]::Is64BitProcess -or -not [Environment]::UserInteractive -or
    -not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Run interactively in elevated 64-bit Windows PowerShell as the researcher deployment administrator.'
}
$adminSid = $identity.User.Value
$adminSids = @(Get-LocalGroupMember -SID 'S-1-5-32-544' | ForEach-Object { $_.SID.Value })
$excluded = @('Administrator','Guest','DefaultAccount','WDAGUtilityAccount',
              'WsiAccount','CodexSandboxOffline','CodexSandboxOnline')
$candidates = @(Get-LocalUser | Where-Object {
    $_.Enabled -and $_.Name -notin $excluded -and
    $_.SID.Value -ne $adminSid -and $_.SID.Value -notin $adminSids
})
if ($candidates.Count -eq 0) {
    throw 'No separate enabled local training account. No key was generated.'
}
$candidates | Select-Object Name,SID | Format-Table -AutoSize | Out-Host
$name = Read-Host 'Existing researcher-controlled non-administrator local training account'
$training = @($candidates | Where-Object { $_.Name -ieq $name })
if ($training.Count -ne 1) { throw 'The selected account did not pass the identity checks.' }
$out = Join-Path $env:LOCALAPPDATA ('RAFT-R1A-Public-' + [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'"))
$pythonRoot = 'D:\ProgramData\anaconda\envs\pytorch'
$zip = (Resolve-Path -LiteralPath $ReleaseZip).ProviderPath
$oldPath = $env:PATH
try {
    $env:PATH = "$pythonRoot;$pythonRoot\Library\bin;$pythonRoot\Scripts;$oldPath"
    $pythonScript = @'
from base64 import b64encode
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

zip_path, output_path, admin_sid, trainer_sid, trainer_name = sys.argv[1:]
output = Path(output_path)
package = Path(zip_path).read_bytes()
expected = "41c79a30cdaac34247127435e6bef1a1e80a2a6ea0b02a130f4f5dd32419fb52"
if sha256(package).hexdigest() != expected or output.exists():
    raise SystemExit("Release fingerprint mismatch or output collision; no key generated.")
prefix = "RAFT_CHIFENG_H96_WP8_2_20261123/"
with TemporaryDirectory(prefix="RAFT-R1A-verified-release-", dir=output.parent) as staging:
    root = Path(staging)
    with ZipFile(BytesIO(package)) as archive:
        manifest = archive.read(prefix + "SHA256_MANIFEST.txt").decode("utf-8")
        for line in manifest.splitlines():
            digest, name = line.split("  ", 1)
            parts = PurePosixPath(name)
            if parts.is_absolute() or ".." in parts.parts or "\\" in name or ":" in name:
                raise SystemExit("Invalid release member")
            raw = archive.read(prefix + name)
            if sha256(raw).hexdigest() != digest:
                raise SystemExit("Release member fingerprint mismatch")
            target = root.joinpath(*parts.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
    sys.path.insert(0, str(root))
    from deploy.grant_materials import material, trust_template, validate_payload, write_new
    from src.authorization import canonical, verify

    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    end = (now + timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%SZ")
    grant_id = "r1a-" + now.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:10]
    issuer = "windows-sid-" + admin_sid
    # The new project-specific key exists only in this signing process.
    key = Ed25519PrivateKey.generate()
    public = key.public_key()
    raw_public = public.public_bytes_raw()
    pub_hash = sha256(raw_public).hexdigest()
    key_id = "r1a-ed25519-" + pub_hash[:24]
    payload = material(root, issuer, key_id, grant_id, start, end)
    validate_payload(root, payload)
    signature = key.sign(canonical(payload))
    del key
    public.verify(signature, canonical(payload))
    policy = trust_template(payload, b64encode(raw_public).decode("ascii"))
    grant = {"payload": payload, "signature_ed25519_base64": b64encode(signature).decode("ascii")}
    for fit_id in payload["fit_ids"]:
        verify(grant, policy, root, "R1-A", fit_id, now=now)
    output.mkdir(exist_ok=False)
    write_new(output / f"grant-{grant_id}.json", grant)
    write_new(output / "trusted-deployment-v1.json", policy)
    write_new(output / "PUBLIC_SIGNING_RECEIPT.json",
              {"grant_id": grant_id, "key_id": key_id, "issuer": issuer,
               "signed_utc": start, "expires_utc": end, "fit_count": len(payload["fit_ids"]),
               "public_key_sha256": pub_hash, "trusted_writer_sid": admin_sid,
               "training_account": trainer_name, "training_sid": trainer_sid,
               "release_zip_sha256": expected, "signature_preflight": "48/48",
               "deployment_status": "public artifacts staged only"})
    print(f"Public signing artifacts: {output}")
    print(f"Grant ID: {grant_id}; Key ID: {key_id}; expires UTC: {end}")
    print(f"TrustedWriterSid: {admin_sid}; training account: {trainer_name}")
    print("Signature verified. Production deployment and ACL checks are still required.")
'@
    & {
        $pythonScript | & (Join-Path $pythonRoot 'python.exe') -I -B - $zip $out $adminSid $training[0].SID.Value $training[0].Name
        if ($LASTEXITCODE -ne 0) { throw "Local signing helper stopped (exit $LASTEXITCODE)." }
    }
} finally {
    $env:PATH = $oldPath
}
