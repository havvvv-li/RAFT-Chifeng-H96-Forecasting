"""Frozen development target container. File reads are owned by the formal entry."""
from hashlib import sha256
from io import BytesIO

import numpy as np

from .data import DOMAINS, H

PHYS_SHA = "7dce433e2634cfb5a9c3a27fd71970f78f4c17cda83bd7cc720005dd44d3668c"
LABEL_SHA = "8075bfa0d79cb6a31a2ec6d9d598b4430056b0b77610f2bb996851de204bd8a5"
SLOTS = DOMAINS["Cold-Val"][1] * H
EXPECTED_ARRAYS = {"time", "values", "mask", "alt", "mean", "scale"}


def decode_phys(payload, expected_sha):
    """Validate the bound bytes before exposing the target matrix."""
    if sha256(payload).hexdigest() != expected_sha:
        raise ValueError("Phys SHA256 does not match the approved asset")
    grid = np.arange("2022-01-01", "2022-12-01", np.timedelta64(15, "m"), dtype="datetime64[m]")
    with np.load(BytesIO(payload), allow_pickle=False) as data:
        if len(data.files) != len(EXPECTED_ARRAYS) or set(data.files) != EXPECTED_ARRAYS:
            raise ValueError("Unexpected Phys member inventory")
        time, values, mask, alt = (data[name] for name in ("time", "values", "mask", "alt"))
        if (time.dtype != np.dtype("datetime64[m]") or not np.array_equal(time, grid)
                or values.shape != (SLOTS, 17) or values.dtype != np.float64
                or mask.shape != (SLOTS,) or mask.dtype != np.bool_
                or alt.shape != (SLOTS,) or alt.dtype != np.float64):
            raise ValueError("Phys schema or exact 15-minute grid differs")
        power = values[:, :3].copy()
    if not np.isfinite(power).all() or not np.isfinite(alt).all():
        raise ValueError("Nonfinite Phys power or recorded altitude")
    if not np.array_equal(mask, alt <= -3) or np.any(power[mask, 1] != 0):
        raise ValueError("Historical mask or nighttime PV rule differs")
    # Never apply the old stored mean/scale or any prediction-side clipping.
    return power, mask, alt

