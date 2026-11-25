from pathlib import Path
import subprocess
import sys

import pytest
import torch

from src.data import H
from src.evaluation import stratified_metrics, retrieval_diagnostics
from src.plan import Fit
from src.raft import MemoryBank
from src.runner import run_synthetic


def test_existing_labels_are_only_posthoc():
    y = torch.ones(3, H, 3)
    used = {"ECF-B2": [True, None, False], "GB/T 20484–2017": [False, False, None]}
    result = stratified_metrics(y, y, "cold", used)
    assert result["ECF-B2"]["unknown"]["days"] == 1
    assert result["GB/T 20484–2017"]["negative"]["days"] == 2
    assert result["GB/T 20484–2017"]["positive"]["metrics"] is None
    assert result["ECF-B2"]["positive"]["metrics"]["mae"] == [0.] * 3
    with pytest.raises(ValueError):
        stratified_metrics(y, y, "test", used)


def test_disallowed_cli_scope_does_not_create_output(tmp_path):
    output = tmp_path / "never-created"
    root = Path(__file__).resolve().parents[1]
    denied = subprocess.run(
        [sys.executable, str(root / "R1_TRAINING_ENTRY.py"), "--scope", "real",
         "--authorization-file", str(tmp_path / "does_not_exist"), "--output", str(output)],
        cwd=root, capture_output=True, check=False,
    )
    assert denied.returncode != 0 and b"PREPARATION_ONLY" in denied.stderr
    assert not output.exists()


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA required for GPU evidence")
@pytest.mark.parametrize("mode", ("Uni-Wind", "Multi"))
def test_cuda_runner_end_to_end(mode, tmp_path):
    run = run_synthetic(Fit(mode, 720, 20, 0), tmp_path / mode, device="cuda", epochs=1)
    assert run["initial"] != run["updated"]
    for slot in ("O", "C", "final"):
        assert run["checkpoints"].restore(slot, run["model"])["epoch"] == 1


@pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA required for GPU evidence")
def test_gpu_matches_cpu_non_tied_ranking():
    generator = torch.Generator().manual_seed(901)
    data = torch.randn(3000, 3, generator=generator)
    x = torch.randn(32, 720, 3, generator=generator)
    bank = MemoryBank(data, 720)
    cpu = bank.retrieve(x, 20)
    gpu = bank.retrieve(x.cuda(), 20)
    for ids, ids_cuda, v, v_cuda in zip(cpu.indices, gpu.indices, cpu.trajectories, gpu.trajectories):
        assert torch.equal(ids, ids_cuda.cpu())
        torch.testing.assert_close(v, v_cuda.cpu(), atol=4e-6, rtol=3e-5)
    summary = retrieval_diagnostics(gpu, bank.periods)
    assert len(summary[4]["topm_pearson"]) == 32

