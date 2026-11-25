"""Conditional program totals using the measured full-cardinality synthetic timings."""
import csv
from itertools import product
from pathlib import Path
from audit.build_indices import emit
from src.data import LENGTHS


def main():
    root = Path(__file__).resolve().parent
    with (root / "RTX3050_RESOURCE_MEASUREMENTS.csv").open() as handle:
        timings = {(int(r["L"]), int(r["channels"]), r["variant"]):
                   float(r["projected_fit_s_10_epochs_excluding_io"]) for r in csv.DictReader(handle)}
    a = sum(3 * timings[l, c, "full"] for c in (1, 1, 1, 3) for l in LENGTHS)
    r1_est, r2_est, joint_est = [], [], []
    for c in (1, 1, 1, 3):
        cases = []
        for o, k in product(LENGTHS, repeat=2):
            for same_m in ((True, False) if o == k else (False,)):
                r1 = 9 * sum(timings[l, c, "full"] for l in {o, k})
                references = (o,) if same_m else (o, k)
                r2 = 3 * sum(timings[l, c, variant] for l in references for variant in ("B", "D", "F", "I"))
                cases.append((r1, r2, r1 + r2))
        r1_est.append([item[0] for item in cases])
        r2_est.append([item[1] for item in cases])
        joint_est.append([item[2] for item in cases])
    rows = [("R1-A", 48, 48, a, a)]
    for name, lo, hi, estimates, base in (
        ("R1-B", 36, 72, r1_est, 0), ("R1_TOTAL", 84, 120, r1_est, a),
        ("R2_TRAINED", 48, 96, r2_est, 0), ("PROGRAM", 132, 216, joint_est, a),
    ):
        rows.append((name, lo, hi, base + sum(map(min, estimates)), base + sum(map(max, estimates))))
    emit(root / "PROGRAM_RESOURCE_BUDGET.csv", ("scope", "min_fits", "max_fits",
         "synthetic_projection_low_s_excluding_io", "synthetic_projection_high_s_excluding_io"), rows)


if __name__ == "__main__":
    main()

