"""Read-only, fail-closed authorization preflight for a future formal deployment."""
import base64
import binascii
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .data import MODES
from .plan import TRACKS, stage_a, stage_b, stage_r2
from .phys import PHYS_SHA

TRUST_PATH = Path(r"D:\ProgramData\RAFT-Chifeng-H96\trusted-deployment-v1.json")
FILES = (
    "protocol/01_PROTOCOL_V1.4.1.md",
    "protocol/WP8_PROTOCOL_ERRATA.md",
    "protocol/03_CONFIG_MANIFEST.yaml",
    "audit/R1_TASK_REGISTRY.csv",
    "audit/R2_TASK_REGISTRY.csv",
    "R1_CONFIGS.yaml",
    "R2_CONFIGS.yaml",
    "protocol/WP8_1_PHYS_BINDING.md",
    "REAL_TRAINING_ENTRY.py",
    "src/authorization.py",
    "src/formal_runner.py",
    "src/runner.py",
    "src/phys.py",
    "src/raft.py",
    "src/data.py",
    "src/plan.py",
    "src/evaluation.py",
    "protocol/WP8_2_R1A_RELEASE.md",
    "src/r1a_campaign.py",
    "R1A_BATCH_ENTRY.py",
    "deploy/Run-R1A.ps1",
    "deploy/Test-R1AAcl.ps1",
    "deploy/grant_materials.py",
    "deploy/sign_r1a.py",
)
ROLES = {
    "power_train_ordinary": ("2022-01-01", "2022-11-27"),
    "power_cold": ("2022-11-28", "2022-11-30"),
    "ecf_development_labels": ("2022-01-01", "2022-11-30"),
    "gb_development_labels": ("2022-01-01", "2022-11-30"),
}
PAYLOAD_FIELDS = {
    "schema", "purpose", "protocol_version", "errata_version", "issuer", "key_id",
    "grant_id", "not_before_utc", "expires_utc", "artifact_sha256", "assets",
    "stage", "fit_ids", "selection", "scope", "target_view",
}
STAGES = {"R1-A", "R1-B", "R2"}
LIMIT = 1024 * 1024


class AuthorizationDenied(PermissionError):
    pass


def must(condition, message):
    if not condition:
        raise AuthorizationDenied(message)


def exact_fields(value, keys):
    must(type(value) is dict and set(value) == set(keys), "Missing or unexpected fields")


def string_id(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", value) is not None


def is_hash(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def canonical(payload):
    return json.dumps(payload, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")).encode("ascii")


def no_duplicates(items):
    result = {}
    for key, value in items:
        must(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def reject_json_constant(_):
    raise AuthorizationDenied("Nonfinite JSON number")


def read_json(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    must(len(raw) <= LIMIT, "Authorization metadata too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=reject_json_constant)


def utc(value):
    must(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value),
         "Expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def fit_id(fit):
    return f"{fit.mode}:{fit.length}:{fit.m}:{fit.seed}:{fit.variant}"


def allowed_ids(stage, selection):
    if stage == "R1-A":
        must(selection == {}, "Stage A must have empty selection")
        return {fit_id(fit) for fit in stage_a()}
    exact_fields(selection, (f"{mode}/{track}" for mode in MODES for track in TRACKS))
    parsed = {}
    for group, config in selection.items():
        mode, track = group.split("/")
        if stage == "R1-B":
            must(type(config) is int and config in (96, 192, 336, 720), "Invalid selected L")
            parsed[mode, track] = config
        else:
            must(type(config) is list and len(config) == 2 and all(type(x) is int for x in config),
                 "R2 requires selected L and m")
            parsed[mode, track] = tuple(config)
    if stage == "R1-B":
        return {fit_id(fit) for fit in stage_b(parsed)[0]}
    return {fit_id(fit) for *_, action, fits in stage_r2(parsed) if action == "fit" for fit in fits}


def verify(envelope, trust, artifact_root, requested_stage, requested_fit, *, now=None):
    """Return admitted signed metadata. This function never opens power or labels."""
    try:
        exact_fields(envelope, ("payload", "signature_ed25519_base64"))
        exact_fields(trust, ("schema", "signers", "revoked_grant_ids", "approved_assets", "target_view"))
        must(trust["schema"] == "raft-h96-deployment-trust/v1", "Unknown deployment policy")
        payload = envelope["payload"]
        exact_fields(payload, PAYLOAD_FIELDS)
        issuer, key_id, grant_id = (payload[field] for field in ("issuer", "key_id", "grant_id"))
        must(all(map(string_id, (issuer, key_id, grant_id))), "Invalid grant or signer identifier")
        must(type(trust["revoked_grant_ids"]) is list and grant_id not in trust["revoked_grant_ids"],
             "Grant revoked or unavailable")
        signer = trust["signers"][key_id]
        exact_fields(signer, ("issuer", "public_key_ed25519_base64", "allowed_stages"))
        must(issuer == signer["issuer"], "Issuer mismatch")
        stages = signer["allowed_stages"]
        must(type(stages) is list and all(isinstance(s, str) and s in STAGES for s in stages),
             "Invalid signer stage policy")
        key = base64.b64decode(signer["public_key_ed25519_base64"], validate=True)
        signature = base64.b64decode(envelope["signature_ed25519_base64"], validate=True)
        Ed25519PublicKey.from_public_bytes(key).verify(signature, canonical(payload))

        must(payload["schema"] == "raft-h96-training-grant/v1" and payload["purpose"] == "raft-chifeng-h96"
             and payload["protocol_version"] == "V1.4.1" and payload["errata_version"] == "WP8-E1",
             "Wrong grant schema, project, protocol or errata")
        now = datetime.now(timezone.utc) if now is None else now
        must(utc(payload["not_before_utc"]) <= now < utc(payload["expires_utc"]),
             "Grant outside its validity period")
        stage = payload["stage"]
        must(stage in STAGES and stage == requested_stage and stage in stages,
             "Stage not authorized")
        must(payload["scope"] == "development_fit_and_checkpoint_no_final_test",
             "Invalid scope")
        must(payload["target_view"] in ("native", "historical_label_phys")
             and payload["target_view"] == trust["target_view"], "Target view not admitted")

        assets = payload["assets"]
        exact_fields(assets, ROLES)
        exact_fields(trust["approved_assets"], ROLES)
        for role, (start, end) in ROLES.items():
            item = assets[role]
            exact_fields(item, ("sha256", "start_day", "end_day"))
            must(is_hash(item["sha256"]) and item["start_day"] == start and item["end_day"] == end
                 and item == trust["approved_assets"][role], "Unapproved development asset identity")
        head = assets["power_train_ordinary"]["sha256"]
        cold = assets["power_cold"]["sha256"]
        if payload["target_view"] == "historical_label_phys":
            must(head == cold == PHYS_SHA, "Phys must use the single audited container for both scopes")
        else:
            must(head != cold, "Native metadata requires distinct files")

        fit_ids = payload["fit_ids"]
        must(type(fit_ids) is list and all(isinstance(f, str) for f in fit_ids),
             "Fit list must be an array of identities")
        unique = set(fit_ids)
        must(len(unique) == len(fit_ids) and requested_fit in unique and unique <= allowed_ids(stage, payload["selection"]),
             "Duplicate, unregistered or out-of-scope fit")
        hashes = payload["artifact_sha256"]
        exact_fields(hashes, FILES)
        for artifact, expected in hashes.items():
            must(is_hash(expected) and sha256((Path(artifact_root) / artifact).read_bytes()).hexdigest() == expected,
                 "Protocol, config or registry fingerprint mismatch")
        return payload
    except (KeyError, TypeError, ValueError, OSError, InvalidSignature, binascii.Error) as error:
        raise AuthorizationDenied("Authorization denied: invalid trust, signature or grant metadata") from error


def load_preflight(grant_id, artifact_root, stage, fit):
    must(string_id(grant_id), "Invalid grant ID")
    grant_path = TRUST_PATH.parent / "grants" / f"grant-{grant_id}.json"
    try:
        must(TRUST_PATH.resolve() == TRUST_PATH and grant_path.resolve() == grant_path,
             "Deployment metadata must not be redirected")
        trust = read_json(TRUST_PATH)
        envelope = read_json(grant_path)
        must(envelope["payload"]["grant_id"] == grant_id, "Grant identifier mismatch")
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise AuthorizationDenied("Authorization denied: trusted policy or grant unavailable") from error
    return verify(envelope, trust, artifact_root, stage, fit)

