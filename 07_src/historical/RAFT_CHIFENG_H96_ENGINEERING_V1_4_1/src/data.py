"""Frozen development windows. All positions are on the full 15-minute grid."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np

H = 96
LENGTHS = (96, 192, 336, 720)
MODES = ("Uni-Wind", "Uni-PV", "Uni-Load", "Multi")
CHANNELS = ("Wind", "PV", "Load")
START = datetime(2022, 1, 1)
STEP = timedelta(minutes=15)
DOMAINS = {"Train": (0, 263), "Ordinary Val": (263, 331), "Cold-Val": (331, 334)}
NATIVE_SHA = "558b790a2bcd55ccc7151719022048b9a2f9c1f88ed1f4483d55f29b76b674fe"


@dataclass(frozen=True)
class Window:
    target_day: int
    length: int

    @property
    def target(self):
        return self.target_day * H

    @property
    def start(self):
        return self.target - self.length

    @property
    def end(self):
        return self.target + H


def timestamp(slot):
    return START + int(slot) * STEP


def windows(length, domain):
    if length not in LENGTHS or domain not in DOMAINS:
        raise ValueError("Unsupported history or development domain")
    lo, hi = DOMAINS[domain]
    return tuple(w for day in range(lo, hi) if (w := Window(day, length)).start >= 0)


def memory_starts(length, train_slots=DOMAINS["Train"][1] * H):
    if length not in LENGTHS or train_slots < length + H:
        raise ValueError("Insufficient Train history")
    return np.arange(train_slots - length - H + 1, dtype=np.int64)


def load_frozen_development(directory):
    """Read the registered Train/Ordinary Val native export for window audits."""
    path = Path(directory).resolve() / "CHIFENG_TRAIN_ORDINARY_VAL_NATIVE.npz"
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Native export must be a direct file")
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != NATIVE_SHA:
        raise ValueError("Unrecognized development export")
    days = np.arange("2022-01-01", "2022-11-28", dtype="datetime64[D]")
    grid = days[:, None] + np.arange(H) * np.timedelta64(15, "m")
    with np.load(BytesIO(payload), allow_pickle=False) as native:
        if not np.array_equal(native["dates"].astype("datetime64[ns]"), days) or not np.array_equal(native["power_times"].astype("datetime64[ns]"), grid):
            raise ValueError("Frozen development timestamp grid differs")
        values = native["power_15min"]
        split = native["split"].astype(str)
    if values.shape != (331, H, 3) or not np.isfinite(values).all():
        raise ValueError("Invalid native power shape or values")
    expected_split = np.repeat(("Train", "Validation"), (263, 68))
    if not np.array_equal(split, expected_split):
        raise ValueError("Frozen Train/Ordinary Val split differs")
    return values.reshape(-1, 3), split


@dataclass(frozen=True)
class Scaler:
    mean: np.ndarray
    scale: np.ndarray

    @classmethod
    def fit_train(cls, train):
        train = np.asarray(train, dtype=np.float64)
        if train.ndim != 2 or not len(train) or not np.isfinite(train).all():
            raise ValueError("Expected finite Train data [T,C]")
        scale = train.std(axis=0)
        return cls(train.mean(axis=0), np.where(scale == 0, 1, scale))

    def transform(self, values):
        return ((values - self.mean) / self.scale).astype(np.float32)

    def inverse(self, values):
        return values * self.scale + self.mean


def channel_values(values, mode):
    if mode not in MODES or values.ndim != 2 or values.shape[1] != 3:
        raise ValueError("Use registered modes with Wind/PV/Load data")
    if mode == "Multi":
        return values
    index = MODES.index(mode)
    return values[:, index:index + 1]

