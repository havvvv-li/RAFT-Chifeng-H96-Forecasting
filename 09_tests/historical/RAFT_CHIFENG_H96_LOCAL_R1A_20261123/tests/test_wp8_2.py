import json
from pathlib import Path

import pytest
from deploy.grant_materials import material, validate_payload, trust_template
from src import formal_runner as formal, r1a_campaign as campaign
from src.authorization import AuthorizationDenied
from src.evaluation import LABELS

ROOT = Path(__file__).resolve().parents[1]


def package_grant():
    return material(ROOT, "synthetic-issuer", "test-key", "synthetic-grant",
                    "2026-11-23T00:00:00Z", "2026-11-24T00:00:00Z")


def test_unsigned_payload_exact_and_other_stages_denied(monkeypatch):
    payload = package_grant()
    validate_payload(ROOT, payload)
    assert len(payload["fit_ids"]) == len(set(payload["fit_ids"])) == 48
    assert payload["fit_ids"] == campaign.roster(ROOT)
    assert trust_template(payload, "placeholder")["signers"]["test-key"]["allowed_stages"] == ["R1-A"]
    payload["fit_ids"].pop()
    with pytest.raises(ValueError):
        validate_payload(ROOT, payload)
    with pytest.raises(AuthorizationDenied, match="exactly the 48"):
        formal.require_r1a_grant(payload)
    def unexpected(*args):
        pytest.fail("R1-B/R2 must be rejected before authorization metadata or data access")
    monkeypatch.setattr(formal, "load_preflight", unexpected)
    for stage in ("R1-B", "R2"):
        with pytest.raises(AuthorizationDenied, match="only enables R1-A"):
            formal.run_signed_fit("synthetic", stage, "irrelevant", ROOT)


def test_development_labels_keep_unknown_and_both_schemes_separate():
    row = {"cold_label": "NOT_COLD", "gb_trigger_history": "0", "gb_valid": "True"}
    rows = [dict(row) for _ in range(334)]
    rows[331] = {"cold_label": "UNDETERMINED", "gb_trigger_history": "1", "gb_valid": "False"}
    rows[332] = {"cold_label": "COLD", "gb_trigger_history": "1", "gb_valid": "True"}
    strata = formal.development_strata(rows)
    assert len(strata["ordinary"][LABELS[0]]) == 68
    assert strata["cold"][LABELS[0]] == [None, True, False]
    assert strata["cold"][LABELS[1]] == [None, True, False]


def test_campaign_48_tasks_and_verified_restart(tmp_path, monkeypatch):
    payload = package_grant()
    monkeypatch.setattr(campaign, "load_preflight", lambda *args: payload)
    monkeypatch.setattr(formal, "RUNS_ROOT", tmp_path)
    called = []
    def write_fixture(grant_id, stage, task, artifact_root):
        called.append(task)
        dest = tmp_path / task.replace(":", "__")
        (dest / "checkpoint").mkdir(parents=True)
        for name in ("O", "C", "final"):
            (dest / "checkpoint" / f"{name}.pt").write_bytes(f"synthetic {task} {name}".encode())
        fit = formal.fit_from_id(task)
        s = {"O": float(fit.length) / 1000, "C": (1000 - fit.length) / 1000}
        formal.write_record(dest / "CHECKPOINT_METRICS.json",
                            {"slots": {track: {"scores": s} for track in ("O", "C")}})
        formal.write_record(dest / "TASK_RECEIPT.json",
                            {"fit_id": task, "status": "complete", "stage": stage,
                             "binding": formal.output_binding(payload),
                             "outputs_sha256": {name: formal.file_digest(dest/name) for name in formal.OUTPUT_NAMES}})
    monkeypatch.setattr(formal, "run_signed_fit", write_fixture)
    path = campaign.campaign(payload["grant_id"], ROOT)
    assert called == payload["fit_ids"]
    audit = json.loads(path.read_text())
    assert audit["completed_fits"] == 48
    assert audit["selection"]["L_by_mode_and_track"]["Multi/O"] == 96
    assert audit["selection"]["L_by_mode_and_track"]["Multi/C"] == 720
    assert audit["selection"]["L_by_mode_and_track"]["Uni-Wind/O"] == 96
    assert campaign.campaign(payload["grant_id"], ROOT) != path
    assert len(called) == 48
    corrupted = tmp_path / called[0].replace(":", "__") / "checkpoint/O.pt"
    corrupted.write_bytes(b"changed")
    with pytest.raises(ValueError, match="modified"):
        campaign.campaign(payload["grant_id"], ROOT)
    assert len(called) == 48


@pytest.mark.parametrize("status", [None, "failed_requires_review", "reserved"])
def test_campaign_stops_at_existing_unknown_or_failed_task(tmp_path, monkeypatch, status):
    payload = package_grant()
    monkeypatch.setattr(campaign, "load_preflight", lambda *args: payload)
    monkeypatch.setattr(formal, "RUNS_ROOT", tmp_path)
    task = payload["fit_ids"][0]
    present = tmp_path / task.replace(":", "__")
    present.mkdir()
    if status is not None:
        formal.write_record(present / "TASK_RECEIPT.json", {"status": status})
    def unexpected(*args):
        pytest.fail("Failed task must not be retried or skipped")
    monkeypatch.setattr(formal, "run_signed_fit", unexpected)
    with pytest.raises(ValueError):
        campaign.campaign(payload["grant_id"], ROOT)
    logs = list((tmp_path / "_campaign_logs").glob("*.jsonl"))
    assert "stopped_for_review" in logs[0].read_text()


def test_release_denial_precedes_output(tmp_path, monkeypatch):
    root = tmp_path / "never-created"
    monkeypatch.setattr(formal, "RUNS_ROOT", root)
    def deny(*args):
        raise AuthorizationDenied("missing grant fixture")
    monkeypatch.setattr(campaign, "load_preflight", deny)
    with pytest.raises(AuthorizationDenied):
        campaign.campaign("synthetic", ROOT)
    assert not root.exists()

