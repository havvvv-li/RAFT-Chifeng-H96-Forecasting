"""Frozen fit identity and O/C selection from three independent seeds."""
from dataclasses import dataclass
from itertools import product
from math import isfinite
from statistics import fmean

from .data import LENGTHS, MODES
from .raft import TOP_M

SEEDS = (0, 1, 2)
TRACKS = ("O", "C")
TRAINED_R2 = ("B", "D", "F", "I")


@dataclass(frozen=True, order=True)
class Fit:
    mode: str
    length: int
    m: int
    seed: int
    variant: str = "full"

    def __post_init__(self):
        if (self.mode not in MODES or self.length not in LENGTHS or self.m not in TOP_M
                or self.seed not in SEEDS or self.variant not in ("full", *TRAINED_R2)):
            raise ValueError("Fit is outside V1.4.1")


def stage_a():
    return tuple(Fit(*args) for args in product(MODES, LENGTHS, (20,), SEEDS))


def choose(table, candidates, track):
    """table[Fit] is a mapping of its best Checkpoint-O/C domain MSE."""
    scores = {}
    for config, fits in candidates.items():
        values = [table[fit][track] for fit in fits]
        if len(values) != 3 or not all(isfinite(v) and v >= 0 for v in values):
            raise ValueError("Three finite nonnegative checkpoint metrics required")
        scores[config] = fmean(values)
    best = min(scores.values())
    winners = [config for config, score in scores.items() if score == best]
    if len(winners) != 1:
        raise ValueError(f"Selection tie requires a recorded decision: {winners}")
    return winners[0], scores


def select_lengths(table):
    selected, audit = {}, {}
    for mode, track in product(MODES, TRACKS):
        candidates = {length: tuple(Fit(mode, length, 20, seed) for seed in SEEDS) for length in LENGTHS}
        selected[mode, track], audit[mode, track] = choose(table, candidates, track)
    return selected, audit


def stage_b(lengths):
    per_track = {
        (mode, track): tuple(Fit(mode, lengths[mode, track], m, seed)
                             for m, seed in product(TOP_M, SEEDS))
        for mode, track in product(MODES, TRACKS)
    }
    union = {fit for fits in per_track.values() for fit in fits}
    return tuple(sorted(fit for fit in union if fit.m != 20)), per_track


def select_m(lengths, table):
    selected, audit = {}, {}
    for mode, track in product(MODES, TRACKS):
        length = lengths[mode, track]
        candidates = {m: tuple(Fit(mode, length, m, seed) for seed in SEEDS) for m in TOP_M}
        m, audit[mode, track] = choose(table, candidates, track)
        selected[mode, track] = (length, m)
    return selected, audit


def stage_r2(selected):
    targets = {}
    for mode, track in product(MODES, TRACKS):
        length, m = selected[mode, track]
        targets.setdefault((mode, length, m), []).append(track)
    jobs = []
    for (mode, length, m), tracks in targets.items():
        base = tuple(Fit(mode, length, m, seed) for seed in SEEDS)
        for variant in ("A", "B", "C", "D", "F", "H", "I"):
            if variant in TRAINED_R2:
                fits = tuple(Fit(mode, length, m, seed, variant) for seed in SEEDS)
                action = "fit"
            elif variant == "C":
                fits, action = (), "deterministic"
            else:
                fits, action = base, "reuse_R1"
            jobs.append((mode, length, m, tuple(tracks), variant, action, fits))
    return tuple(jobs)

