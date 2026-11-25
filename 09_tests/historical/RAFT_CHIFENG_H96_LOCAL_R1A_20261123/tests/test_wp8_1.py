import base64
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
import csv
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import numpy as np
import pytest
import torch

from src import authorization as auth, formal_runner as formal
from src.data import H, Scaler, windows
from src.phys import decode_phys

ROOT = Path(__file__).resolve().parents[1]
TASK = "Multi:96:20:0:full"


def fake_phys(*, bad_time=False, bad_night=False):
    times = np.arange("2022-01-01", "2022-12-01", np.timedelta64(15, "m"), dtype="datetime64[m]")
    if bad_time:
        times[-1] = np.datetime64("2022-12-01T00:00")
    n = len(times)
    values = np.random.default_rng(41).normal(size=(n, 17))
    # Make validation conspicuously different so any scaler contamination is visible.
    values[263 * H:, :3] += 40
    mask = np.arange(n) % H < 40
    values[mask, 1] = 0
    if bad_night:
        values[0, 1] = 50
    file = BytesIO()
    np.savez(file, time=times, values=values, mask=mask, alt=np.where(mask, -5.0, 5.0),
             mean=np.full(17, 999.0), scale=np.full(17, 999.0))
    return file.getvalue(), values[:, :3]


def fake_labels():
    header = "date,cold_label,gb_trigger_history,gb_valid\n"
    return (header + "".join(f"{date(2022,1,1)+timedelta(days=i)},NOT_COLD,0,True\n"
                             for i in range(334))).encode()


@pytest.mark.parametrize("field", ("hash", "time", "night"))
def test_phys_rejects_invalid_bound_content(field):
    raw, _ = fake_phys(bad_time=field == "time", bad_night=field == "night")
    with pytest.raises(ValueError):
        decode_phys(raw, "0" * 64 if field == "hash" else sha256(raw).hexdigest())


def test_real_gate_before_any_input_or_write(monkeypatch, tmp_path):
    made = tmp_path / "not_created"
    def deny(*args):
        raise auth.AuthorizationDenied("missing signing material")
    def unexpected(*args):
        pytest.fail("attempted development access without authorization")
    monkeypatch.setattr(formal, "load_preflight", deny)
    monkeypatch.setattr(formal, "read_bound_file", unexpected)
    monkeypatch.setattr(formal, "_fit_development", unexpected)
    monkeypatch.setattr(formal, "RUNS_ROOT", made)
    with pytest.raises(auth.AuthorizationDenied):
        formal.run_signed_fit("fixture", "R1-A", TASK, ROOT)
    assert not made.exists()


def test_native_grant_cannot_read_or_route_into_phys(monkeypatch):
    monkeypatch.setattr(formal, "load_preflight", lambda *args: {"target_view": "native"})
    def unexpected(*args):
        pytest.fail("attempted development access with wrong target view")
    monkeypatch.setattr(formal, "read_bound_file", unexpected)
    with pytest.raises(auth.AuthorizationDenied, match="approved Phys"):
        formal.run_signed_fit("valid-metadata-but-native", "R1-A", TASK, ROOT)


def test_full_synthetic_formal_route_and_reservation(monkeypatch, tmp_path):
    from src import runner
    raw, power = fake_phys()
    label_bytes = fake_labels()
    p_hash, l_hash = (sha256(data).hexdigest() for data in (raw, label_bytes))
    phys_path, label_path = tmp_path / "synthetic.npz", tmp_path / "synthetic.csv"
    phys_path.write_bytes(raw)
    label_path.write_bytes(label_bytes)
    deploy = tmp_path / "deploy"
    (deploy / "grants").mkdir(parents=True)
    (deploy / "runs").mkdir()
    trust_path = deploy / "trusted-deployment-v1.json"
    key = Ed25519PrivateKey.generate()
    def b64(data):
        return base64.b64encode(data).decode()
    assets = {role: {"sha256": p_hash if role.startswith("power_") else l_hash,
                     "start_day": span[0], "end_day": span[1]} for role, span in auth.ROLES.items()}
    trust = {"schema": "raft-h96-deployment-trust/v1", "approved_assets": deepcopy(assets),
             "target_view":"historical_label_phys", "revoked_grant_ids": [],
             "signers": {"test": {"issuer": "test", "public_key_ed25519_base64": b64(key.public_key().public_bytes_raw()),
                                  "allowed_stages": ["R1-A"]}}}
    trust_path.write_text(json.dumps(trust), encoding="utf-8")
    payload = {"schema": "raft-h96-training-grant/v1", "purpose": "raft-chifeng-h96",
               "protocol_version": "V1.4.1", "errata_version": "WP8-E1", "issuer": "test", "key_id": "test",
               "grant_id": "synthetic", "not_before_utc": "2026-11-23T00:00:00Z",
               "expires_utc": "2026-11-24T00:00:00Z",
               "artifact_sha256": {p: sha256((ROOT/p).read_bytes()).hexdigest() for p in auth.FILES},
               "assets": assets, "stage": "R1-A", "fit_ids": sorted(auth.allowed_ids("R1-A", {})), "selection": {},
               "scope": "development_fit_and_checkpoint_no_final_test", "target_view":"historical_label_phys"}
    envelope = {"payload": payload, "signature_ed25519_base64": b64(key.sign(auth.canonical(payload)))}
    (deploy/"grants/grant-synthetic.json").write_text(json.dumps(envelope), encoding="utf-8")
    monkeypatch.setattr(auth, "TRUST_PATH", trust_path)
    monkeypatch.setattr(auth, "PHYS_SHA", p_hash)
    monkeypatch.setattr(formal, "PHYS_SHA", p_hash)
    monkeypatch.setattr(formal, "LABEL_SHA", l_hash)
    monkeypatch.setattr(formal, "PHYS_PATH", phys_path)
    monkeypatch.setattr(formal, "LABEL_PATH", label_path)
    monkeypatch.setattr(formal, "RUNS_ROOT", deploy/"runs")
    monkeypatch.setattr(formal, "EPOCH_CAP", 1)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    verify = auth.verify
    monkeypatch.setattr(auth, "verify", lambda *args: verify(*args, now=datetime(2026,11,23,8,tzinfo=timezone.utc)))

    expected_train = Scaler.fit_train(power[:263*H])
    bank_init = runner.MemoryBank
    def inspected_bank(train, *args):
        np.testing.assert_array_equal(train.numpy(), expected_train.transform(power[:263*H]))
        return bank_init(train, *args)
    monkeypatch.setattr(runner, "MemoryBank", inspected_bank)
    output = formal.run_signed_fit("synthetic", "R1-A", TASK, ROOT)
    assert len(windows(96, "Ordinary Val")) == 68 and len(windows(96, "Cold-Val")) == 3
    receipt = json.loads((output/"TASK_RECEIPT.json").read_text())
    report = json.loads((output/"CHECKPOINT_METRICS.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "complete"
    assert set(report["selected_domains"]["O"]) == {"ordinary"}
    assert set(report["selected_domains"]["C"]) == {"cold"}
    for slot, domain in (("O", "ordinary"), ("C", "cold")):
        assert report["cross_domains"][slot][domain]["normalized_mse"] == pytest.approx(report["slots"][slot]["scores"][slot])
    for slot in ("O","C","final"):
        assert set(report["cross_domains"][slot]) == {"ordinary", "cold"}
        for domain, days in (("ordinary", 68), ("cold", 3)):
            scores = report["cross_domains"][slot][domain]
            for groups in scores["label_strata"].values():
                assert groups["negative"]["days"] == days and groups["unknown"]["days"] == 0
        saved = torch.load(output/"checkpoint"/f"{slot}.pt", weights_only=True)
        np.testing.assert_array_equal(saved["scaler_mean"], expected_train.mean)
        assert saved["binding"]["phys_sha256"] == p_hash and saved["epoch"] == 1
    with pytest.raises(FileExistsError):
        formal.run_signed_fit("synthetic", "R1-A", TASK, ROOT)
    spec = formal.fit_from_id(TASK)
    handle = runner.Checkpoints(output/"checkpoint", spec, {"phys_sha256": "wrong"}, restore_only=True)
    from src.raft import RAFT
    with pytest.raises(ValueError, match="identity mismatch"):
        handle.restore("O", RAFT(96, 3, 20))

