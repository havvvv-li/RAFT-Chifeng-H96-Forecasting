"""Build and inspect unsigned R1-A materials. This module never opens a key."""
from hashlib import sha256
from pathlib import Path
import argparse
import json

from src.authorization import FILES, ROLES, string_id, utc
from src.phys import LABEL_SHA, PHYS_SHA
from src.r1a_campaign import roster

ROOT = Path(__file__).resolve().parents[1]


def material(root, issuer, key_id, grant_id, not_before, expires):
    assets = {role: {"sha256": PHYS_SHA if role.startswith("power_") else LABEL_SHA,
                     "start_day": bounds[0], "end_day": bounds[1]}
              for role, bounds in ROLES.items()}
    ids = roster(root)
    return {"schema": "raft-h96-training-grant/v1", "purpose": "raft-chifeng-h96",
            "protocol_version": "V1.4.1", "errata_version": "WP8-E1",
            "issuer": issuer, "key_id": key_id, "grant_id": grant_id,
            "not_before_utc": not_before, "expires_utc": expires,
            "artifact_sha256": {f: sha256((root / f).read_bytes()).hexdigest() for f in FILES},
            "assets": assets, "stage": "R1-A", "fit_ids": ids, "selection": {},
            "scope": "development_fit_and_checkpoint_no_final_test",
            "target_view": "historical_label_phys"}


def trust_template(payload, public_key):
    return {"schema": "raft-h96-deployment-trust/v1", "target_view": payload["target_view"],
            "approved_assets": payload["assets"], "revoked_grant_ids": [],
            "signers": {payload["key_id"]: {"issuer": payload["issuer"],
                                            "public_key_ed25519_base64": public_key,
                                            "allowed_stages": ["R1-A"]}}}


def validate_payload(root, payload):
    identity = tuple(payload[field] for field in ("issuer", "key_id", "grant_id"))
    if not all(map(string_id, identity)) or any(value.startswith("REPLACE_") for value in identity):
        raise ValueError("Set the researcher issuer, key ID and grant ID explicitly")
    start, end = (payload[field] for field in ("not_before_utc", "expires_utc"))
    if utc(start) >= utc(end):
        raise ValueError("Grant validity interval is empty")
    if payload != material(root, *identity, start, end):
        raise ValueError("Payload differs from the release, approved assets, or complete R1-A roster")


def write_new(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("issuer", "key-id", "grant-id", "not-before", "expires", "out"):
        parser.add_argument("--" + arg, required=True)
    args = parser.parse_args()
    payload = material(ROOT, args.issuer, args.key_id, args.grant_id, args.not_before, args.expires)
    validate_payload(ROOT, payload)
    write_new(args.out, payload)


if __name__ == "__main__":
    main()

