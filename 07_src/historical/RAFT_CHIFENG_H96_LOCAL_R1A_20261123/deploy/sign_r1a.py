"""Researcher-only signing tool. Run privately with a pre-existing Ed25519 PEM key."""
import argparse
import base64
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path

from cryptography.hazmat.primitives.serialization import load_pem_private_key
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.authorization import canonical, read_json, utc
from .grant_materials import ROOT, trust_template, validate_payload, write_new


def b64(raw):
    return base64.b64encode(raw).decode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--payload", type=Path, required=True)
    parser.add_argument("--private-key", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    payload = read_json(args.payload)
    validate_payload(ROOT, payload)
    if utc(payload["expires_utc"]) <= datetime.now(timezone.utc):
        raise ValueError("The grant has already expired")
    if args.private_key.resolve().is_relative_to(ROOT):
        raise ValueError("Keep the private key outside the release")
    if args.out_dir.exists():
        raise FileExistsError("Use a fresh local signing output directory")
    pem = args.private_key.read_bytes()
    password = getpass("Encrypted Ed25519 PEM password: ").encode() if b"ENCRYPTED PRIVATE KEY" in pem else None
    key = load_pem_private_key(pem, password=password)
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("The private key must be Ed25519")
    signature = key.sign(canonical(payload))
    public = key.public_key()
    public.verify(signature, canonical(payload))
    args.out_dir.mkdir()
    write_new(args.out_dir / f"grant-{payload['grant_id']}.json",
              {"payload": payload, "signature_ed25519_base64": b64(signature)})
    write_new(args.out_dir / "trusted-deployment-v1.json", trust_template(payload, b64(public.public_bytes_raw())))
    print("Wrote signed grant and public-only policy. No deployment was performed.")


if __name__ == "__main__":
    main()

