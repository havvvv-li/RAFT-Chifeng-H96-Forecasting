"""Shared fit and checkpoint mechanics. The public synthetic entry generates all of its data."""
from dataclasses import asdict
from hashlib import sha256
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import torch

from .data import H, Window, channel_values, Scaler
from .raft import MemoryBank, RAFT

BATCH = 32
EPOCH_CAP = 10
PATIENCE = 10
LR = .0001


def type1_after_epoch(epoch):
    """Match upstream utils/tools.py. Epoch numbers start at 1."""
    return LR * (.5 ** (epoch - 1))


def require_preparation_scope(scope, authorization_file=None):
    # This distribution has no researcher trust anchor or approved authorization schema.
    # In particular, an arbitrary file path is never opened to infer authorization.
    if scope != "synthetic" or authorization_file is not None:
        raise PermissionError("PREPARATION_ONLY: only internally generated synthetic data is available")


def windows_tensor(data, spec, days):
    items = [Window(day, spec.length) for day in days]
    x = torch.stack([data[w.start:w.target] for w in items])
    y = torch.stack([data[w.target:w.end] for w in items])
    return x, y, [w.start for w in items]


def metrics(prediction, target):
    residual = prediction - target
    mse = residual.square().mean((0, 1))
    denominator = (target - target.mean((0, 1))).square().sum((0, 1))
    r2 = torch.where(denominator > 0, 1 - residual.square().sum((0, 1)) / denominator, torch.nan)
    return {"mse": mse.tolist(), "rmse": mse.sqrt().tolist(),
            "mae": residual.abs().mean((0, 1)).tolist(), "r2": r2.tolist(),
            "ramp_mae": residual.diff(dim=1).abs().mean((0, 1)).tolist(),
            "daily_mse": residual.square().mean(1).tolist(),
            "pointwise_mae": residual.abs().mean(0).tolist()}


class Checkpoints:
    def __init__(self, path, spec, binding=None, *, restore_only=False):
        self.path = Path(path)
        if not restore_only:
            self.path.mkdir(parents=True, exist_ok=False)
        self.restore_only = restore_only
        self.binding = binding
        self.identity = asdict(spec)
        self.best = {"O": float("inf"), "C": float("inf")}

    def _save(self, slot, epoch, model, optimizer, scores, scaler):
        state = dict(identity=self.identity, epoch=epoch, model=model.state_dict(),
                     optimizer=optimizer.state_dict(), scores=scores, binding=self.binding,
                     scaler_mean=scaler.mean.tolist(), scaler_scale=scaler.scale.tolist())
        with NamedTemporaryFile(dir=self.path, delete=False) as handle:
            temp = Path(handle.name)
        try:
            torch.save(state, temp)
            temp.replace(self.path / (slot + ".pt"))
        finally:
            temp.unlink(missing_ok=True)

    def observe(self, epoch, model, optimizer, ordinary, cold, scaler):
        if self.restore_only:
            raise PermissionError("Read-only checkpoint handle")
        scores = {"O": ordinary, "C": cold}
        if not all(isfinite(value) and value >= 0 for value in scores.values()):
            raise ValueError("Invalid checkpoint metric")
        improved_o = ordinary < self.best["O"]
        for slot, score in scores.items():
            if score < self.best[slot]:
                self._save(slot, epoch, model, optimizer, scores, scaler)
                self.best[slot] = score
        self._save("final", epoch, model, optimizer, scores, scaler)
        return improved_o

    def restore(self, slot, model, optimizer=None):
        if slot not in ("O", "C", "final"):
            raise ValueError("Unknown checkpoint slot")
        state = torch.load(self.path / (slot + ".pt"), weights_only=True, map_location="cpu")
        if state["identity"] != self.identity or state.get("binding") != self.binding:
            raise ValueError("Checkpoint fit identity mismatch")
        model.load_state_dict(state["model"])
        if optimizer is not None:
            optimizer.load_state_dict(state["optimizer"])
        return state


def _prepared(model, data, spec, days, bank, device, training):
    x, y, starts = windows_tensor(data, spec, days)
    if bank is None:
        return x, y, None
    caches = [[] for _ in model.periods]
    for offset in range(0, len(x), BATCH):
        sl = slice(offset, offset + BATCH)
        result = bank.retrieve(x[sl].to(device), model.m, starts[sl] if training else None)
        for cache, retrieved in zip(caches, result.trajectories):
            cache.append(retrieved.cpu())
    return x, y, tuple(torch.cat(parts) for parts in caches)


def _predict(model, data, device):
    x, _, retrieval = data
    with torch.no_grad():
        predictions = []
        for start in range(0, len(x), BATCH):
            sl = slice(start, start + BATCH)
            parts = None if retrieval is None else tuple(item[sl].to(device) for item in retrieval)
            predictions.append(model(x[sl].to(device), parts).cpu())
    return torch.cat(predictions)


def run_synthetic(spec, output, *, scope="synthetic", authorization_file=None,
                  epochs=2, device="cpu"):
    require_preparation_scope(scope, authorization_file)
    if type(epochs) is not int or not 1 <= epochs <= EPOCH_CAP:
        raise ValueError("Invalid synthetic epoch count")
    generator = torch.Generator().manual_seed(spec.seed)
    train_days, ordinary_days, cold_days = 28, 3, 3
    raw = torch.randn((train_days + ordinary_days + cold_days) * H, 3, generator=generator).numpy()
    return _fit_development(spec, output, raw, (train_days, ordinary_days, cold_days),
                            epochs, device, generator=generator)


def _fit_development(spec, output, raw, partition_sizes, epochs, device, *, generator, binding=None):
    train_days, ordinary_days, cold_days = partition_sizes
    if np.shape(raw) != ((train_days + ordinary_days + cold_days) * H, 3):
        raise ValueError("Development power does not match the declared partitions")
    raw = channel_values(raw, spec.mode)
    train_slots = train_days * H
    scaler = Scaler.fit_train(raw[:train_slots])
    values = torch.from_numpy(scaler.transform(raw))
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(spec.seed)
        model = RAFT(spec.length, values.shape[1], spec.m, spec.variant).to(device)
    bank = None if spec.variant == "B" else MemoryBank(values[:train_slots], spec.length, model.periods, model.offset)
    train = _prepared(model, values, spec, range((spec.length + H - 1) // H, train_days), bank, device, True)
    ordinary = _prepared(model, values, spec, range(train_days, train_days + ordinary_days), bank, device, False)
    cold = _prepared(model, values, spec, range(train_days + ordinary_days, train_days + ordinary_days + cold_days), bank, device, False)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    checkpoints = Checkpoints(output, spec, binding)
    initial = fingerprint(model)
    wait = 0
    for epoch in range(1, epochs + 1):
        model.train()
        x, y, retrieval = train
        for ids in torch.randperm(len(x), generator=generator).split(BATCH):
            optimizer.zero_grad(set_to_none=True)
            parts = None if retrieval is None else tuple(item[ids].to(device) for item in retrieval)
            loss = torch.nn.functional.mse_loss(model(x[ids].to(device), parts), y[ids].to(device))
            loss.backward()
            optimizer.step()
        model.eval()
        o_score = float((_predict(model, ordinary, device) - ordinary[1]).square().mean())
        c_score = float((_predict(model, cold, device) - cold[1]).square().mean())
        wait = 0 if checkpoints.observe(epoch, model, optimizer, o_score, c_score, scaler) else wait + 1
        for group in optimizer.param_groups:
            group["lr"] = type1_after_epoch(epoch)
        if wait >= PATIENCE:
            break
    return {"initial": initial, "updated": fingerprint(model), "model": model,
            "checkpoints": checkpoints, "ordinary": ordinary, "cold": cold}


def fingerprint(model):
    return sha256(b"".join(p.detach().cpu().numpy().tobytes() for p in model.parameters())).hexdigest()


def report_checkpoint(run, slot, device="cpu", *, domains=("ordinary", "cold"), extension=None):
    model = run["model"]
    state = run["checkpoints"].restore(slot, model)
    result = {}
    scaler = Scaler(np.array(state["scaler_mean"]), np.array(state["scaler_scale"]))
    for domain in domains:
        data = run[domain]
        pred, target = _predict(model, data, device), data[1]
        physical_pred = torch.from_numpy(scaler.inverse(pred.numpy()))
        physical_target = torch.from_numpy(scaler.inverse(target.numpy()))
        result[domain] = dict(normalized_mse=float((pred-target).square().mean()),
                              **metrics(physical_pred, physical_target))
        if extension is not None:
            result[domain].update(extension(physical_pred, physical_target, domain))
    return result

