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

from .authorization import AuthorizationDenied, load_preflight, must, allowed_ids
from .data import DOMAINS
from .evaluation import LABELS, stratified_metrics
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
    rows = list(reader)
    if [r["date"] for r in rows] != dates:
        raise ValueError("Development label date grid differs")
    return rows


def development_strata(rows):
    ecf_flags = {"COLD": True, "NOT_COLD": False, "NON_COLD": False,
                 "NORMAL": False, "NONCOLD": False, "UNDETERMINED": None}
    result = {}
    for name, bounds in (("ordinary", DOMAINS["Ordinary Val"]), ("cold", DOMAINS["Cold-Val"])):
        days = rows[slice(*bounds)]
        try:
            result[name] = {
                LABELS[0]: [ecf_flags[row["cold_label"]] for row in days],
                LABELS[1]: [{"0": False, "1": True}[row["gb_trigger_history"]]
                            if {"True": True, "False": False}[row["gb_valid"]] else None
                            for row in days],
            }
        except KeyError as error:
            raise ValueError("Unsupported development label encoding") from error
    return result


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


OUTPUT_NAMES = ("checkpoint/O.pt", "checkpoint/C.pt", "checkpoint/final.pt", "CHECKPOINT_METRICS.json")


def require_r1a_grant(grant):
    require_phys(grant)
    fit_ids = grant.get("fit_ids", ())
    must(grant.get("stage") == "R1-A" and grant.get("selection") == {}
         and len(fit_ids) == 48 and set(fit_ids) == allowed_ids("R1-A", {}),
         "Grant must cover exactly the 48 R1-A tasks")


def output_binding(grant):
    return {"phys_sha256": PHYS_SHA, "label_sha256": LABEL_SHA,
            "artifacts": grant["artifact_sha256"], "target_view": grant["target_view"]}


def file_digest(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


def sha256_stream(stream):
    checksum = sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        checksum.update(block)
    return checksum.hexdigest()


def run_signed_fit(grant_id, stage, task_id, artifact_root):
    must(stage == "R1-A", "This release only enables R1-A")
    grant = load_preflight(grant_id, artifact_root, stage, task_id)
    require_r1a_grant(grant)
    power, strata = load_development_snapshot()
    return _run_verified_fit(RUNS_ROOT, task_id, power, strata, output_binding(grant),
                             {"grant_id": grant["grant_id"], "issuer": grant["issuer"]})


def load_development_snapshot():
    power, _, _ = decode_phys(read_bound_file(PHYS_PATH), PHYS_SHA)
    return power, development_strata(check_labels(read_bound_file(LABEL_PATH)))


def _run_verified_fit(runs, task_id, power, strata, binding, authorization_record):
    """Run one prepared task after its public entry has authorized data and execution."""
    spec = fit_from_id(task_id)
    if runs.resolve() != runs or not runs.is_dir():
        raise PermissionError("Provision an unredirected runs directory")
    fit_root = runs / task_id.replace(":", "__")
    if fit_root.resolve() != fit_root:
        raise PermissionError("Task directory must not be redirected")
    fit_root.mkdir(exist_ok=False)
    receipt = {"status": "reserved", "fit_id": task_id, "stage": "R1-A",
               "binding": binding, **authorization_record}
    record = fit_root / "TASK_RECEIPT.json"
    write_record(record, receipt)
    try:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        partition_sizes = tuple(stop - start for start, stop in DOMAINS.values())
        run = _fit_development(spec, fit_root / "checkpoint", power, partition_sizes,
                               EPOCH_CAP, device, binding=binding,
                               generator=torch.Generator().manual_seed(spec.seed))
        def labeled_metrics(prediction, target, domain):
            return {"label_strata": stratified_metrics(prediction, target, domain, strata[domain])}

        scored = {slot: report_checkpoint(run, slot, device, extension=labeled_metrics)
                  for slot in ("O", "C", "final")}
        slots = {}
        for slot in ("O", "C", "final"):
            state = run["checkpoints"].restore(slot, run["model"])
            slots[slot] = {"epoch": state["epoch"], "scores": state["scores"]}
        selected = {"O": {"ordinary": scored["O"]["ordinary"]},
                    "C": {"cold": scored["C"]["cold"]}}
        write_record(fit_root / "CHECKPOINT_METRICS.json",
                     {"cross_domains": scored, "selected_domains": selected, "slots": slots})
        outputs = {name: file_digest(fit_root / name) for name in OUTPUT_NAMES}
    except Exception:
        write_record(record, dict(receipt, status="failed_requires_review"))
        raise
    write_record(record, dict(receipt, status="complete", outputs_sha256=outputs))
    return fit_root

