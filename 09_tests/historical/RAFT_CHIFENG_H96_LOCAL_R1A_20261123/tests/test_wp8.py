import base64
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
import torch
import yaml
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src import authorization as auth
from src.data import MODES, Scaler
from src.plan import TRACKS, stage_a, stage_b, stage_r2
from src.r2_c import predict, evaluate
from src.raft import MemoryBank, PERIODS
from src.runner import type1_after_epoch

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 11, 23, 8, tzinfo=timezone.utc)


def b64(data):
    return base64.b64encode(data).decode("ascii")


@pytest.fixture
def grant():
    key = Ed25519PrivateKey.generate()
    assets = {role: dict(sha256=sha256(role.encode()).hexdigest(), start_day=start, end_day=end)
              for role, (start, end) in auth.ROLES.items()}
    trust = dict(schema="raft-h96-deployment-trust/v1", revoked_grant_ids=[],
                 signers={"fixture-key": dict(issuer="fixture-authority",
                     public_key_ed25519_base64=b64(key.public_key().public_bytes_raw()),
                     allowed_stages=["R1-A", "R1-B", "R2"])},
                 approved_assets=deepcopy(assets), target_view="native")
    request = auth.fit_id(stage_a()[0])
    payload = dict(schema="raft-h96-training-grant/v1", purpose="raft-chifeng-h96",
                   protocol_version="V1.4.1", errata_version="WP8-E1",
                   issuer="fixture-authority", key_id="fixture-key", grant_id="synthetic-fixture",
                   not_before_utc="2026-11-23T00:00:00Z", expires_utc="2026-11-24T00:00:00Z",
                   artifact_sha256={p: sha256((ROOT/p).read_bytes()).hexdigest() for p in auth.FILES},
                   assets=assets, stage="R1-A", fit_ids=[request], selection={},
                   scope="development_fit_and_checkpoint_no_final_test", target_view="native")
    return key, trust, payload, request


def seal(key, payload):
    return {"payload": payload, "signature_ed25519_base64": b64(key.sign(auth.canonical(payload)))}


def test_signature_preflight_reads_only_release_artifacts(grant, monkeypatch):
    key, trust, payload, request = grant
    original = Path.read_bytes
    read = []
    def watched(path):
        relative = path.relative_to(ROOT).as_posix()
        assert relative in auth.FILES
        read.append(relative)
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", watched)
    out = auth.verify(seal(key, payload), trust, ROOT, "R1-A", request, now=NOW)
    assert out["grant_id"] == "synthetic-fixture" and set(read) == set(auth.FILES)


@pytest.mark.parametrize("mutate", ["tamper", "unknown_key", "expired", "extend_final", "duplicate",
                                     "wrong_config_hash", "unapproved_view", "revoked", "wrong_stage"])
def test_signed_or_unsigned_denial(grant, mutate):
    key, trust, payload, request = grant
    envelope = seal(key, payload)
    action = "R1-A"
    if mutate == "tamper":
        envelope["payload"]["issuer"] = "other"
    elif mutate == "unknown_key":
        trust["signers"] = {}
    elif mutate == "expired":
        payload["expires_utc"] = "2026-11-23T08:00:00Z"
    elif mutate == "extend_final":
        payload["assets"]["power_cold"]["end_day"] = "2022-12-31"
        trust["approved_assets"] = deepcopy(payload["assets"])
    elif mutate == "duplicate":
        payload["fit_ids"].append(request)
    elif mutate == "wrong_config_hash":
        payload["artifact_sha256"]["R1_CONFIGS.yaml"] = "0" * 64
    elif mutate == "unapproved_view":
        payload["target_view"] = "historical_label_phys"
    elif mutate == "revoked":
        trust["revoked_grant_ids"] = [payload["grant_id"]]
    elif mutate == "wrong_stage":
        action = "R2"
    if mutate != "tamper":
        envelope = seal(key, payload)
    with pytest.raises(auth.AuthorizationDenied):
        auth.verify(envelope, trust, ROOT, action, request, now=NOW)


def test_unknown_grant_path_never_opened(monkeypatch):
    def deny(_):
        pytest.fail("Protected metadata or data must not be opened for an invalid grant identifier")
    monkeypatch.setattr(auth, "read_json", deny)
    with pytest.raises(auth.AuthorizationDenied):
        auth.load_preflight("../sealed.csv", ROOT, "R1-A", "missing")


@pytest.mark.parametrize("channels", [1, 3])
def test_r2_c_equals_finest_upstream_trajectory(channels):
    gen = torch.Generator().manual_seed(17)
    values = torch.randn(1500, channels, generator=gen)
    q = torch.randn(3, 96, channels, generator=gen)
    full = MemoryBank(values, 96)
    single = MemoryBank(values, 96, periods=(1,))
    x, trace = predict(single, q, 5)
    retrieved = full.retrieve(q, 5)
    assert full.periods == PERIODS == (4, 2, 1)
    torch.testing.assert_close(x, retrieved.trajectories[-1] + q[:, -1:])
    assert torch.equal(trace.indices[0], retrieved.indices[-1])
    scaler = Scaler.fit_train(np.ones((10, channels)))
    stats, _ = evaluate(single, q, x, 5, "cold", scaler)
    assert stats["normalized_mse"] == 0.
    with pytest.raises(ValueError):
        evaluate(single, q, x, 5, "Final Test", scaler)


def test_registry_bounds_relative_to_configs():
    a = stage_a()
    assert len(set(a)) == 48
    for shared in (True, False):
        lengths = {(mode, track): 96 if shared or track == "O" else 192 for mode in MODES for track in TRACKS}
        b, refs = stage_b(lengths)
        assert len(b) == len(set(b)) == (36 if shared else 72)
        assert len(refs) == 8 and set(a).isdisjoint(b)
        c = stage_r2({key: (length, 1) for key, length in lengths.items()})
        fits = [f for *_, action, fs in c if action == "fit" for f in fs]
        assert len(fits) == len(set(fits)) == (48 if shared else 96)
        assert all(not ids for *_, method, ids in c if method == "deterministic")
        for phase, choice in (("R1-B", {f"{m}/{t}": l for (m, t), l in lengths.items()}),
                              ("R2", {f"{m}/{t}": [l, 1] for (m, t), l in lengths.items()})):
            candidate = b if phase == "R1-B" else fits
            assert auth.allowed_ids(phase, choice) == {auth.fit_id(f) for f in candidate}
    r2 = yaml.safe_load((ROOT/"R2_CONFIGS.yaml").read_text(encoding="utf-8"))
    assert r2["variants"]["C"]["periods"] == [1] and r2["variants"]["C"]["action"] == "deterministic"
    assert r2["fit_only"] == ["B","D","F","I"]
    r1 = yaml.safe_load((ROOT/"R1_CONFIGS.yaml").read_text(encoding="utf-8"))
    assert r1["epoch_cap"] == 10 and r1["batch_size"] == 32 and r1["schedule"] == "type1"
    assert [type1_after_epoch(i) for i in (1, 2, 3)] == [.0001, .00005, .000025]


def test_public_entry_stops_after_synthetic_preflight(grant, monkeypatch, tmp_path):
    import json
    import sys
    import R1_TRAINING_ENTRY

    key, trust, payload, request = grant
    protected = tmp_path / "protected"
    grants = protected / "grants"
    grants.mkdir(parents=True)
    trust_path = protected / "trusted-deployment-v1.json"
    trust_path.write_text(json.dumps(trust), encoding="utf-8")
    (grants / "grant-synthetic-fixture.json").write_text(json.dumps(seal(key, payload)), encoding="utf-8")
    monkeypatch.setattr(auth, "TRUST_PATH", trust_path)
    verify = auth.verify
    monkeypatch.setattr(auth, "verify", lambda *args: verify(*args, now=NOW))
    output = tmp_path / "never_created"
    monkeypatch.setattr(sys, "argv", ["entry", "--scope", "real", "--grant-id", "synthetic-fixture",
                                     "--stage", "R1-A", "--fit", request, "--output", str(output)])
    with pytest.raises(PermissionError, match="grant verified; real execution is disabled"):
        R1_TRAINING_ENTRY.main()
    assert not output.exists()


def test_cold_feedback_cannot_change_model_or_optimizer(monkeypatch, tmp_path):
    from src import runner
    from src.plan import Fit
    spec = Fit("Multi", 96, 5, 0)
    base = runner.run_synthetic(spec, tmp_path / "base", epochs=3)
    predict = runner._predict
    calls = 0
    def shifted(model, data, device):
        nonlocal calls
        calls += 1
        result = predict(model, data, device)
        return result if calls % 2 else result + 100
    monkeypatch.setattr(runner, "_predict", shifted)
    changed = runner.run_synthetic(spec, tmp_path / "changed", epochs=3)
    assert calls == 6 and base["updated"] == changed["updated"]
    first = base["checkpoints"].restore("final", base["model"])
    second = changed["checkpoints"].restore("final", changed["model"])
    assert first["epoch"] == second["epoch"] == 3
    assert first["scores"]["O"] == second["scores"]["O"]
    assert first["scores"]["C"] != second["scores"]["C"]
    assert first["optimizer"]["param_groups"] == second["optimizer"]["param_groups"]


def test_csv_task_identity_against_planner_and_config():
    import csv
    with (ROOT/"audit/R1_TASK_REGISTRY.csv").open() as stream:
        r1 = list(csv.DictReader(stream))
    with (ROOT/"audit/R2_TASK_REGISTRY.csv").open() as stream:
        r2 = list(csv.DictReader(stream))
    a = {f'{row["mode"]}:{row["L"]}:{row["m"]}:{row["seed"]}:full'
         for row in r1 if row["action"] == "fit"}
    assert a == {auth.fit_id(f) for f in stage_a()}
    assert sum(row["action"] == "conditional_fit" for row in r1) == 72
    assert sum(row["action"] == "reuse_R1-A" for row in r1) == 24
    assert sum(row["action"] == "fit" for row in r2) == 96
    assert {row["variant"] for row in r2 if row["action"] == "fit"} == set("BDFI")
    assert sum(row["variant"] == "C" and "period=1" in row["condition"] for row in r2) == 8
