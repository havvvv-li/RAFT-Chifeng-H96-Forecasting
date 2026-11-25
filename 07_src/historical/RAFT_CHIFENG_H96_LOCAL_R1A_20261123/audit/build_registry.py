"""Export reviewable R1/R2 tables. Conditional tables have no selected real L/m."""
from pathlib import Path
from itertools import product
from xml.etree import ElementTree
from audit.build_indices import emit
from src.data import MODES
from src.plan import stage_a, TRACKS, SEEDS, TRAINED_R2
from src.raft import TOP_M


def run():
    out = Path(__file__).resolve().parent
    r1 = [("R1-A", f.mode, f.length, f.m, f.seed, "O/C", "fit", "fixed")
          for f in stage_a()]
    for mode, track, m, seed in product(MODES, TRACKS, TOP_M, SEEDS):
        r1.append(("R1-B", mode, "L_" + track, m, seed, track,
                   "reuse_R1-A" if m == 20 else "conditional_fit", "dedupe mode,L,m,seed"))
    emit(out / "R1_TASK_REGISTRY.csv", ("stage", "mode", "L", "m", "seed", "track", "action", "condition"), r1)
    r2 = []
    for mode, track, variant in product(MODES, TRACKS, "ABCDFHI"):
        action = "fit" if variant in TRAINED_R2 else "deterministic" if variant == "C" else "reuse_R1"
        condition = "per-mode O/C dedupe by (L,m)"
        if variant == "C":
            condition += "; period=1 native H96"
        for seed in (() if variant == "C" else SEEDS) or ("",):
            r2.append((variant, mode, "L_" + track, "m_" + track, track, seed, action,
                       condition))
    for variant in ("random", "mismatch"):
        r2.append((variant, "all", "selected", "selected", "O/C", "", "interface_only", "separate authorization"))
    emit(out / "R2_TASK_REGISTRY.csv", ("variant", "mode", "L", "m", "track", "seed", "action", "condition"), r2)
    if (out / "pytest.xml").exists():
        tests = []
        for case in ElementTree.parse(out / "pytest.xml").iter("testcase"):
            status = next((label for label in ("failure", "error", "skipped") if case.find(label) is not None), "pass")
            tests.append((case.get("name"), status, case.get("time")))
        emit(out / "TEST_CASE_RESULTS.csv", ("test", "status", "seconds"), tests)


if __name__ == "__main__":
    run()

