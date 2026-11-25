import json
from pathlib import Path
import shutil

import numpy as np
import pytest
import torch

from src import formal_runner as formal, local_r1a as local
from src.data import H, Scaler
from src.r1a_campaign import roster
from test_wp8_1 import fake_labels, fake_phys

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def local_fixture(tmp_path, monkeypatch):
    power_bytes, power = fake_phys()
    labels = fake_labels()
    p, l = tmp_path / "synthetic_phys.npz", tmp_path / "synthetic_labels.csv"
    p.write_bytes(power_bytes)
    l.write_bytes(labels)
    monkeypatch.setattr(formal, "PHYS_PATH", p)
    monkeypatch.setattr(formal, "LABEL_PATH", l)
    for module in (formal, local):
        monkeypatch.setattr(module, "PHYS_SHA", formal.file_digest(p))
        monkeypatch.setattr(module, "LABEL_SHA", formal.file_digest(l))
    runs = tmp_path / "local_runs"
    monkeypatch.setattr(local, "RUNS", runs)
    monkeypatch.setattr(local, "current_identity", lambda: {"account": local.ACCOUNT, "sid": local.SID})

    root = tmp_path / "release"
    for name in local.ARTIFACTS:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, path)
    approval = local.approved_scope()
    approval["fit_ids"] = roster(root)
    approval["artifacts"] = {f: formal.file_digest(root / f) for f in local.ARTIFACTS}
    write_approval(root, approval)
    return root, runs, approval, power


def write_approval(root, approval):
    (root / local.APPROVAL_NAME).write_text(json.dumps(approval), encoding="utf-8")


@pytest.mark.parametrize("field,value", [("stage", "R1-B"), ("stage", "R2"),
                                         ("scope", "include_final_test"), ("windows_sid", "S-1-0-0")])
def test_local_scope_rejects_outside_approval(local_fixture, field, value, monkeypatch):
    root, runs, approval, _ = local_fixture
    approval[field] = value
    write_approval(root, approval)
    def no_data():
        pytest.fail("Scope check must precede data access")
    monkeypatch.setattr(formal, "load_development_snapshot", no_data)
    with pytest.raises(PermissionError, match="approved scope"):
        local.campaign(root)
    assert not runs.exists()


@pytest.mark.parametrize("change", ["drop", "duplicate", "foreign"])
def test_exact_48_task_ids(local_fixture, change):
    root, runs, approval, _ = local_fixture
    tasks = approval["fit_ids"]
    assert tasks == roster(root) and len(set(tasks)) == 48
    if change == "drop":
        tasks.pop()
    elif change == "duplicate":
        tasks[-1] = tasks[0]
    else:
        tasks[-1] = "Multi:720:1:2:full"
    write_approval(root, approval)
    with pytest.raises(PermissionError, match="roster"):
        local.preflight(root)
    assert not runs.exists()


def test_freeze_mismatch_precedes_data_and_outputs(local_fixture, monkeypatch):
    root, runs, _, _ = local_fixture
    with (root / "src/raft.py").open("a", encoding="utf-8") as stream:
        stream.write("\n# test alteration\n")
    def no_data():
        pytest.fail("Freeze must be verified before asset access")
    monkeypatch.setattr(formal, "load_development_snapshot", no_data)
    with pytest.raises(PermissionError, match="Frozen local artifact"):
        local.preflight(root)
    assert not runs.exists()


def test_final_test_is_not_read_and_december_grid_rejected(local_fixture, monkeypatch):
    root, runs, approval, _ = local_fixture
    (root / "Final_Test_DO_NOT_OPEN.npz").write_bytes(b"sealed test sentinel")
    touched = []
    read = formal.read_bound_file
    def observe(path):
        touched.append(path.name)
        assert path in (formal.PHYS_PATH, formal.LABEL_PATH)
        return read(path)
    monkeypatch.setattr(formal, "read_bound_file", observe)
    preflight = local.campaign(root, preflight_only=True)
    assert preflight["target_slots"] == 334*H
    assert touched == ["synthetic_phys.npz", "synthetic_labels.csv"]
    assert not runs.exists()

    invalid, _ = fake_phys(bad_time=True)
    formal.PHYS_PATH.write_bytes(invalid)
    checksum = formal.file_digest(formal.PHYS_PATH)
    monkeypatch.setattr(formal, "PHYS_SHA", checksum)
    monkeypatch.setattr(local, "PHYS_SHA", checksum)
    approval["phys_sha256"] = checksum
    write_approval(root, approval)
    with pytest.raises(ValueError, match="exact 15-minute grid"):
        local.campaign(root)
    assert not runs.exists()


def test_batch_e2e(local_fixture, monkeypatch):
    root, runs, approval, power = local_fixture
    original = formal._fit_development
    seen = []
    # The entry sees a 334-day synthetic archive. Shorter in-memory synthetic
    # partitions and one epoch keep all 48 real model updates inexpensive.
    small = np.concatenate((power[:28*H], power[263*H:]))
    def fit(spec, output, candidate, partition, epochs, device, **kwargs):
        np.testing.assert_array_equal(candidate, power)
        assert partition == (263, 68, 3)
        seen.append(spec)
        return original(spec, output, small, (28, 68, 3), 1, "cpu", **kwargs)
    monkeypatch.setattr(formal, "_fit_development", fit)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    torch.set_num_threads(2)
    audit = local.campaign(root)
    assert len(seen) == len(set(seen)) == 48
    document = json.loads(audit.read_text(encoding="utf-8"))
    assert document["completed_fits"] == 48
    assert set(document["receipts_sha256"]) == set(approval["fit_ids"])
    first = approval["fit_ids"][0]
    task_dir = runs / first.replace(":", "__")
    result = json.loads((task_dir/"CHECKPOINT_METRICS.json").read_text(encoding="utf-8"))
    assert set(result["cross_domains"]) == {"O", "C", "final"}
    assert all(set(row) == {"ordinary", "cold"} for row in result["cross_domains"].values())
    state = torch.load(task_dir/"checkpoint/O.pt", weights_only=True)
    train_only = Scaler.fit_train(small[:28*H, :1])
    np.testing.assert_array_equal(state["scaler_mean"], train_only.mean)
    assert state["binding"]["execution_mode"] == local.MODE
    assert local.campaign(root) != audit
    assert len(seen) == 48
    (task_dir/"checkpoint/final.pt").write_bytes(b"synthetic corruption")
    with pytest.raises(ValueError, match="modified"):
        local.campaign(root)
    assert len(seen) == 48


def test_existing_unfinished_local_task_stops(local_fixture, monkeypatch):
    root, runs, approval, _ = local_fixture
    task = runs / approval["fit_ids"][0].replace(":", "__")
    task.mkdir(parents=True)
    formal.write_record(task / "TASK_RECEIPT.json", {"status": "failed_requires_review"})
    def no_fit(*args):
        pytest.fail("An unfinished task must not be retried")
    monkeypatch.setattr(formal, "_run_verified_fit", no_fit)
    with pytest.raises(ValueError, match="existing receipt"):
        local.campaign(root)
    assert len(list((runs/"_campaign_logs").glob("*.jsonl"))) == 1

