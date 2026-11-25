from itertools import product
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import pytest
import torch

from src.data import H, LENGTHS, MODES, Scaler, memory_starts, timestamp, windows
from src.plan import Fit, stage_a, select_lengths, stage_b, select_m, stage_r2, TRACKS
from src.raft import MemoryBank, RAFT, direct_retrieval, overlap, pearson_features, pooled
from src.runner import Checkpoints, require_preparation_scope, run_synthetic
from R1_EVALUATION_ENTRY import evaluate_synthetic

torch.set_num_threads(2)

UPSTREAM = Path(__file__).resolve().parents[1] / "evidence" / "upstream"
sys.path.insert(0, str(UPSTREAM))
from models.RAFT import Model as Official
sys.path.remove(str(UPSTREAM))


@pytest.mark.parametrize("length,first", list(zip(LENGTHS, (
    "2022-09-20T00:00", "2022-09-19T00:00", "2022-09-17T12:00", "2022-09-13T12:00"))))
def test_absolute_windows(length, first):
    w = windows(length, "Ordinary Val")[0]
    assert timestamp(w.start).isoformat(timespec="minutes") == first
    assert timestamp(w.target - 1).isoformat(timespec="minutes") == "2022-09-20T23:45"
    assert timestamp(w.target).isoformat(timespec="minutes") == "2022-09-21T00:00"
    assert timestamp(w.end - 1).isoformat(timespec="minutes") == "2022-09-21T23:45"
    assert w.target - w.start == length and w.end - w.target == H
    assert len(windows(length, "Train")) == 263 - (length + 95) // H
    k = memory_starts(length)
    assert k[0] == 0 and (np.diff(k) == 1).all() and k[-1] + length + H == 263 * H
    with pytest.raises(ValueError):
        windows(length, "Final Test")


def test_math_and_invalid_mask():
    a = torch.tensor([[[0.], [2.], [4.], [6.]]])
    assert torch.equal(pooled(a, 2, False), torch.tensor([[[1.], [5.]]]))
    assert torch.equal(pooled(a, 2, True), torch.tensor([[[-4.], [0.]]]))
    z = pearson_features(torch.cat((a, a + 15, -a, a * 0)), 1, True)
    torch.testing.assert_close((z[:1] @ z.T)[0], torch.tensor([1., 1., -1., 0.]))
    q = torch.tensor([400])
    k = torch.tensor([208, 209, 400, 591, 592])
    assert overlap(q, k, 96).tolist() == [[False, True, True, True, False]]
    tiny = MemoryBank(torch.zeros(194, 1), 96)
    with pytest.raises(ValueError, match="Insufficient eligible"):
        tiny.retrieve(torch.zeros(1, 96, 1), 1, [0])


@pytest.mark.parametrize("length,channels", list(product(LENGTHS, (1, 3))))
def test_full_reference_and_backward(length, channels):
    gen = torch.Generator().manual_seed(74)
    train = torch.randn(2 * (length + H) + 300, channels, generator=gen)
    bank = MemoryBank(train, length, block=512)
    model = RAFT(length, channels, 5)
    args = SimpleNamespace(gpu=0, task_name="long_term_forecast", seq_len=length, pred_len=H,
                           enc_in=channels, n_period=3, topm=5)
    official = Official(args)
    official.device = torch.device("cpu")
    official.load_state_dict(model.state_dict())
    official.rt.train_data_all = bank.keys
    official.rt.n_train = bank.count
    official.rt.train_data_all_mg, _ = official.rt.decompose_mg(bank.keys)
    official.rt.y_data_all_mg, _ = official.rt.decompose_mg(bank.values)
    before = model.linear_pred.weight.detach().clone()
    optimizer = torch.optim.Adam(model.parameters(), lr=.0001)
    for training in (True, False):
        starts = [3, bank.count - 1] if training else None
        x = torch.stack([train[s:s+length] for s in starts]) if training else torch.randn(2, length, channels, generator=gen)
        indexing = torch.tensor(starts if training else [0, 0])
        got = bank.retrieve(x, 5, starts)
        expected = official.rt.retrieve(x, indexing, train=training)
        for period, v, ref, idx, score, weight in zip(model.periods, got.trajectories, expected, got.indices, got.scores, got.weights):
            assert (idx < bank.count).all()
            if training:
                assert not overlap(indexing, torch.arange(bank.count), length).gather(1, idx).any()
            assert (score.diff(dim=1) <= 0).all()
            torch.testing.assert_close(weight, (score / .1).softmax(1))
            torch.testing.assert_close(v, ref[:, ::period], atol=3e-6, rtol=2e-5)
        official.retrieval_dict = {"valid": expected}
        ref_prediction = official(x, torch.arange(2), mode="valid")
        pred = model(x, got.trajectories)
        assert pred.shape == (2, 96, channels)
        torch.testing.assert_close(pred, ref_prediction, atol=3e-6, rtol=2e-5)
        optimizer.zero_grad()
        pred.square().mean().backward()
        assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
        optimizer.step()
        official.load_state_dict(model.state_dict())
    assert not torch.equal(model.linear_pred.weight, before)


def test_constant_ties_and_offset():
    train = torch.ones(430, 3)
    bank = MemoryBank(train, 96)
    x = torch.arange(3.).repeat(2, 96, 1)
    result = bank.retrieve(x, 20)
    for ids in result.indices:
        assert torch.equal(ids, torch.zeros(2, bank.count).topk(20, dim=1).indices)
    model = RAFT(96, 3)
    for param in model.parameters():
        param.data.zero_()
    assert torch.equal(model(x, result.trajectories), x[:, -1:].expand(-1, H, -1))


@pytest.mark.parametrize("variant", ("B", "D", "F", "I"))
def test_ablation_shapes(variant):
    x = torch.randn(2, 96, 3)
    model = RAFT(96, 3, 5, variant)
    bank = MemoryBank(torch.randn(900, 3), 96, model.periods, model.offset)
    r = bank.retrieve(x, 5)
    p = model(x, None if variant == "B" else r.trajectories)
    assert p.shape == (2, H, 3)
    p.square().mean().backward()
    assert all(v.grad is not None for v in model.parameters())
    assert model.offset == (variant != "F")
    assert len(model.periods) == (1 if variant == "D" else 3)
    assert hasattr(model, "linear_pred") == (variant not in ("B", "I"))


def test_untrained_retrieval_and_control_interfaces():
    bank = MemoryBank(torch.rand(1200, 3), 96)
    x = torch.rand(2, 96, 3)
    for control in (None, "random", "mismatch"):
        retrieved = bank.retrieve(x, 10, control=control, generator=torch.Generator().manual_seed(3))
        direct = direct_retrieval(x, retrieved, bank.periods)
        assert tuple(direct) == (4, 2, 1)
        assert all(value.shape == (2, H, 3) for value in direct.values())
        torch.testing.assert_close(direct[1], retrieved.trajectories[-1] + x[:, -1:])


@pytest.mark.parametrize("mode", ("Uni-Wind", "Multi"))
def test_synthetic_runner(mode, tmp_path):
    spec = Fit(mode, 720, 20, 0)
    run = run_synthetic(spec, tmp_path / mode)
    assert run["initial"] != run["updated"]
    result = evaluate_synthetic(run)
    for slot, domain in (("O", "ordinary"), ("C", "cold")):
        saved = run["checkpoints"].restore(slot, run["model"])
        assert result[slot][domain]["normalized_mse"] == pytest.approx(saved["scores"][slot])
    assert run["checkpoints"].restore("final", run["model"])["epoch"] == 2


def test_independent_checkpoints(tmp_path):
    spec = Fit("Uni-Wind", 96, 5, 0)
    model = RAFT(96, 1, 5)
    opt = torch.optim.Adam(model.parameters())
    scaler = Scaler.fit_train(np.ones((96, 1)))
    slots = Checkpoints(tmp_path / "controlled", spec)
    assert slots.observe(1, model, opt, 1., 2., scaler)
    with torch.no_grad():
        model.linear_x.bias.add_(1)
    assert not slots.observe(2, model, opt, 2., 1., scaler)
    assert slots.restore("O", model, opt)["epoch"] == 1
    offset = model.linear_x.bias.detach().clone()
    assert slots.restore("C", model, opt)["epoch"] == 2
    torch.testing.assert_close(model.linear_x.bias, offset + 1)
    assert slots.restore("final", model)["epoch"] == 2


def test_gate_before_path_access(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError("External file access attempted")
    monkeypatch.setattr(Path, "open", forbidden)
    monkeypatch.setattr(Path, "read_bytes", forbidden)
    mock = tmp_path / "synthetic_sealed_canary_DO_NOT_OPEN"
    for scope in ("PREPARATION_ONLY", "real", "Cold-Val", "Final Test"):
        with pytest.raises(PermissionError, match="PREPARATION_ONLY"):
            run_synthetic(Fit("Multi", 96, 20, 0), tmp_path / "unused", scope=scope, authorization_file=mock)
    with pytest.raises(PermissionError):
        require_preparation_scope("synthetic", mock)
    with pytest.raises(PermissionError):
        evaluate_synthetic(None, scope="Final Test")


@pytest.mark.parametrize("same", (True, False))
def test_dual_registry_counts(same):
    a = stage_a()
    assert len(a) == 48 and len(set(a)) == 48
    table = {f: {"O": (f.length - 96)**2, "C": (f.length - (96 if same else 192))**2} for f in a}
    lengths, audit = select_lengths(table)
    assert all(len(options) == 4 for options in audit.values())
    fresh, per_track = stage_b(lengths)
    assert len(fresh) == (36 if same else 72)
    assert all(len(fits) == 12 and all(f in table for f in fits if f.m == 20) for fits in per_track.values())
    table.update({f: {"O": (f.m - 1)**2 + 1, "C": (f.m - 1)**2 + 1} for f in fresh})
    for f in a:
        table[f] = {"O": 50., "C": 50.}
    configs, m_audit = select_m(lengths, table)
    assert all(m == 1 for length, m in configs.values())
    tasks = stage_r2(configs)
    assert sum(len(fits) for *_, action, fits in tasks if action == "fit") == (48 if same else 96)
    assert all(len(fits) == 3 for *_, action, fits in tasks if action == "reuse_R1")
    assert all(not fits for *_, action, fits in tasks if action == "deterministic")
    assert set(configs) == set(product(MODES, TRACKS))


def test_ties_and_scaler():
    table = {f: {"O": 1., "C": 1.} for f in stage_a()}
    with pytest.raises(ValueError, match="Selection tie"):
        select_lengths(table)
    scaler = Scaler.fit_train(np.array([[0., 12.], [2., 12.]]))
    np.testing.assert_array_equal(scaler.transform([[100., 11.]]), [[99., -1.]])
    np.testing.assert_array_equal(scaler.inverse([[-1., 0.]]), [[0., 12.]])

