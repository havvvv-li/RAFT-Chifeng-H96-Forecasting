"""Signed Phys entry. There is no formal grant or bootstrap path in this release."""
import csv
from datetime import date, timedelta
from hashlib import sha256
from io import StringIO
import json
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

import torch

from .authorization import AuthorizationDenied, load_preflight, must
from .data import DOMAINS
from .phys import LABEL_SHA, PHYS_SHA, decode_phys
from .plan import Fit
from .runner import EPOCH_CAP, _fit_development, report_checkpoint

PHYS_PATH = Path(r"D:\codex code\ECF_GITHUB_REPOSITORY\repository\runs\CHIFENG_H96_DAYAHEAD_PILOT_PRODUCTION_READY\data\REAL_PV_PHYS_DEVELOPMENT.npz")
LABEL_PATH = Path(r"D:\codex code\ECF_DATA_ROOT\12_CHIFENG_COLDWAVE_DEFINITION_SENSITIVITY_20261111\DAILY_CROSS_LABELS.csv")
RUNS_ROOT = Path(r"D:\ProgramData\RAFT-Chifeng-H96\runs")
LABEL_ROLES = ("ecf_development_labels", "gb_development_labels")


def read_bound_file(path):
    if path.resolve() != path:
        raise AuthorizationDenied("Approved asset path must not be redirected")
    return path.read_bytes()


def require_phys(grant):
    must(grant["target_view"] == "historical_label_phys",
         "This release requires explicitly approved Phys power")
    assets = grant["assets"]
    for role in ("power_train_ordinary", "power_cold"):
        must(assets[role]["sha256"] == PHYS_SHA, "Unapproved Phys content")
    for role in LABEL_ROLES:
        must(assets[role]["sha256"] == LABEL_SHA, "Unapproved development label content")


def check_labels(payload):
    if sha256(payload).hexdigest() != LABEL_SHA:
        raise ValueError("Development labels SHA256 differs")
    dates = [(date(2022, 1, 1) + timedelta(days=i)).isoformat() for i in range(334)]
    reader = csv.DictReader(StringIO(payload.decode("utf-8-sig")))
    if not {"date", "cold_label", "gb_trigger_history", "gb_valid"} <= set(reader.fieldnames or ()):
        raise ValueError("Development label fields differ")
    if [r["date"] for r in reader] != dates:
        raise ValueError("Development label date grid differs")


def fit_from_id(value):
    mode, length, m, seed, variant = value.split(":")
    return Fit(mode, int(length), int(m), int(seed), variant)


def _safe_json(value):
    if isinstance(value, dict):
        return {k: _safe_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_safe_json(v) for v in value]
    return None if isinstance(value, float) and not isfinite(value) else value


def write_record(path, payload):
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as stream:
        temp = Path(stream.name)
        try:
            json.dump(_safe_json(payload), stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        except BaseException:
            stream.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def run_signed_fit(grant_id, stage, task_id, artifact_root):
    grant = load_preflight(grant_id, artifact_root, stage, task_id)
    require_phys(grant)
    spec = fit_from_id(task_id)
    power, _, _ = decode_phys(read_bound_file(PHYS_PATH), PHYS_SHA)
    check_labels(read_bound_file(LABEL_PATH))

    # One atomic task reservation across stages and grants. A failed task remains registered.
    if RUNS_ROOT.resolve() != RUNS_ROOT or not RUNS_ROOT.is_dir():
        raise PermissionError("Provision a protected runs directory before formal use")
    fit_root = RUNS_ROOT / task_id.replace(":", "__")
    fit_root.mkdir(exist_ok=False)
    binding = {"phys_sha256": PHYS_SHA, "label_sha256": LABEL_SHA,
               "artifacts": grant["artifact_sha256"], "target_view": grant["target_view"]}
    receipt = {"status": "reserved", "fit_id": task_id, "stage": stage,
               "grant_id": grant["grant_id"], "issuer": grant["issuer"], "binding": binding}
    record = fit_root / "TASK_RECEIPT.json"
    write_record(record, receipt)
    try:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        partition_sizes = tuple(stop - start for start, stop in DOMAINS.values())
        run = _fit_development(spec, fit_root / "checkpoint", power, partition_sizes,
                               EPOCH_CAP, device, binding=binding,
                               generator=torch.Generator().manual_seed(spec.seed))
        scored = {"O": report_checkpoint(run, "O", device, domains=("ordinary",)),
                  "C": report_checkpoint(run, "C", device, domains=("cold",))}
        # Restore Final under the same binding even though it has no selection duty.
        run["checkpoints"].restore("final", run["model"])
        slots = {}
        for slot in ("O", "C", "final"):
            state = run["checkpoints"].restore(slot, run["model"])
            slots[slot] = {"epoch": state["epoch"], "scores": state["scores"]}
        write_record(fit_root / "CHECKPOINT_METRICS.json", {"selected_domains": scored, "slots": slots})
    except Exception:
        write_record(record, dict(receipt, status="failed_requires_review"))
        raise
    write_record(record, dict(receipt, status="complete"))
    return fit_root

