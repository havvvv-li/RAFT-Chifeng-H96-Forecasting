"""H96 RAFT, based on the MIT-licensed upstream implementation in evidence/upstream."""
from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F

from .data import H, LENGTHS

PERIODS = (4, 2, 1)
TOP_M = (1, 5, 10, 20)
TEMPERATURE = .1


def pooled(x, period, offset):
    result = x.unfold(1, period, period).mean(-1)
    return result - result[:, -1:] if offset else result


def pearson_features(x, period, offset):
    flat = pooled(x, period, offset).repeat_interleave(period, dim=1).flatten(1)
    return F.normalize(flat - flat.mean(1, keepdim=True), dim=1)


def overlap(q, k, length):
    """Half-open intersection of the full two windows, on the stride-1 grid."""
    return (q[:, None] - k[None, :]).abs() < length + H


@dataclass(frozen=True)
class Retrieved:
    trajectories: tuple
    indices: tuple
    scores: tuple
    weights: tuple


class MemoryBank:
    def __init__(self, train, length, periods=PERIODS, offset=True, block=512):
        if length not in LENGTHS or train.ndim != 2 or train.shape[1] not in (1, 3):
            raise ValueError("Expected supported L and [T,1 or 3]")
        if len(train) < length + H or block < 1:
            raise ValueError("Insufficient Train rows or invalid search block")
        self.train = train.detach().to(device="cpu", dtype=torch.float32).clone()
        self.length, self.periods, self.offset, self.block = length, periods, offset, block
        self.count = len(train) - length - H + 1
        self.keys = self.train.unfold(0, length, 1)[:self.count].transpose(1, 2)
        self.values = self.train[length:].unfold(0, H, 1).transpose(1, 2)
        with torch.no_grad():
            self.normalized = tuple(torch.cat([
                pearson_features(block, period, offset)
                for block in self.keys.split(self.block)
            ]) for period in periods)

    @torch.no_grad()
    def retrieve(self, x, m, starts=None, *, control=None, generator=None):
        if m not in TOP_M or m > self.count:
            raise ValueError("Too few candidates or unsupported m")
        if x.ndim != 3 or x.shape[1:] != self.keys.shape[1:]:
            raise ValueError("Query shape does not match the Train bank")
        ids = torch.arange(self.count, device=x.device)
        mask = None
        if starts is not None:
            starts = torch.as_tensor(starts, dtype=torch.long, device=x.device)
            if starts.shape != x.shape[:1] or ((starts < 0) | (starts >= self.count)).any():
                raise ValueError("Invalid absolute Train query starts")
            mask = overlap(starts, ids, self.length)
            if ((~mask).sum(1) < m).any():
                raise ValueError("Insufficient eligible candidates after the Train mask")
        if control not in (None, "random", "mismatch"):
            raise ValueError("Unknown retrieval control")
        if control is not None and generator is None:
            raise ValueError("A CPU generator is required for a negative control")
        permutation = None
        if control == "mismatch":
            cpu_ids = ids.cpu()
            allowed = torch.ones((len(x), self.count), dtype=torch.bool) if mask is None else ~mask.cpu()
            permutation = cpu_ids.repeat(len(x), 1)
            for row, path in enumerate(allowed):
                eligible = cpu_ids[path]
                if len(eligible) < 2:
                    raise ValueError("Key/Value mismatch needs two eligible candidates")
                order = eligible[torch.randperm(len(eligible), generator=generator)]
                permutation[row, order] = order.roll(1)
        all_values, all_indices, all_scores, all_weights = [], [], [], []
        for period, keys in zip(self.periods, self.normalized):
            query = pearson_features(x, period, self.offset)
            scores = torch.cat([query @ part.to(x.device).T for part in keys.split(self.block)], dim=1)
            eligible_scores = scores.masked_fill(mask, -torch.inf) if mask is not None else scores
            if control == "random":
                order = torch.rand(scores.shape, generator=generator).to(x.device)
                if mask is not None:
                    order = order.masked_fill(mask, -torch.inf)
                indices = order.topk(m, dim=1).indices
                best = eligible_scores.gather(1, indices)
            else:
                best, indices = eligible_scores.topk(m, dim=1)
            weights = (best / TEMPERATURE).softmax(1)
            value_indices = indices.cpu()
            if permutation is not None:
                value_indices = permutation.gather(1, value_indices)
            b, channels = x.shape[0], x.shape[2]
            values = self.values[value_indices].reshape(b * m, H, channels)
            values = pooled(values, period, self.offset).reshape(b, m, H // period, channels)
            trajectory = (values * weights.cpu()[:, :, None, None]).sum(1).to(x.device)
            all_values.append(trajectory)
            all_indices.append(indices)
            all_scores.append(best)
            all_weights.append(weights)
        return Retrieved(tuple(all_values), tuple(all_indices), tuple(all_scores), tuple(all_weights))


class RAFT(nn.Module):
    def __init__(self, length, channels, m=20, variant="full"):
        super().__init__()
        if length not in LENGTHS or channels not in (1, 3) or m not in TOP_M:
            raise ValueError("Unsupported RAFT configuration")
        if variant not in ("full", "B", "D", "F", "I"):
            raise ValueError("Unsupported learned variant")
        self.length, self.channels, self.m = length, channels, m
        self.variant = variant
        self.periods = (1,) if variant == "D" else PERIODS
        self.offset = variant != "F"
        self.linear_x = nn.Linear(length, H)
        if variant != "B":
            self.retrieval_pred = nn.ModuleList(nn.Linear(H // g, H) for g in self.periods)
            if variant != "I":
                self.linear_pred = nn.Linear(2 * H, H)

    def forward(self, x, retrieved=None):
        if x.ndim != 3 or x.shape[1:] != (self.length, self.channels):
            raise ValueError("Invalid Query shape")
        offset = x[:, -1:].detach() if self.offset else torch.zeros_like(x[:, -1:])
        local = self.linear_x((x - offset).transpose(1, 2))
        if self.variant == "B":
            return local.transpose(1, 2) + offset
        if retrieved is None or len(retrieved) != len(self.periods):
            raise ValueError("Invalid set of scale trajectories")
        if any(value.shape != (len(x), H // g, self.channels) for value, g in zip(retrieved, self.periods)):
            raise ValueError("Invalid scale trajectory shape")
        aggregate = torch.stack([
            linear(value.transpose(1, 2))
            for linear, value in zip(self.retrieval_pred, retrieved)
        ], dim=1).sum(dim=1)
        pred = local + aggregate if self.variant == "I" else self.linear_pred(torch.cat((local, aggregate), dim=-1))
        return pred.transpose(1, 2) + offset


def direct_retrieval(x, retrieved, periods):
    """Untrained physical-level trajectories, indexed by period for review."""
    return {g: value.repeat_interleave(g, dim=1) + x[:, -1:]
            for g, value in zip(periods, retrieved.trajectories)}

