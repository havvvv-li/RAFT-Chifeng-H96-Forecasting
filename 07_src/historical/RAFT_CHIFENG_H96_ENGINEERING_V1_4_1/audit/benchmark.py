"""Full-cardinality synthetic resource measurements; no development file imports."""
from pathlib import Path
from statistics import median
from time import perf_counter
import torch

from audit.build_indices import emit
from src.data import H, LENGTHS, memory_starts, windows
from src.raft import RAFT, MemoryBank
from src.runner import BATCH, EPOCH_CAP

torch.set_num_threads(2)


def timed(fn, samples=3):
    elapsed = []
    for _ in range(samples):
        torch.cuda.synchronize()
        start = perf_counter()
        fn()
        torch.cuda.synchronize()
        elapsed.append(perf_counter() - start)
    return median(elapsed)


def measure(length, channels, variant):
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    n = len(memory_starts(length))
    data = torch.randn(n + length + H - 1, channels, generator=torch.Generator().manual_seed(91))
    model = RAFT(length, channels, 20, variant).cuda()
    opt = torch.optim.Adam(model.parameters(), lr=.0001)
    starts = torch.arange(BATCH) * H
    query = data[starts[:, None] + torch.arange(length)].cuda()
    target = torch.zeros(BATCH, H, channels, device="cuda")
    bank_s, search_s, host_bytes, search_temp = 0., 0., 0, 0
    retrieved = None
    periods = 0
    if variant != "B":
        start = perf_counter()
        bank = MemoryBank(data, length, model.periods, model.offset)
        bank_s = perf_counter() - start
        baseline = torch.cuda.memory_allocated()
        torch.cuda.reset_peak_memory_stats()
        retrieved = bank.retrieve(query, 20, starts).trajectories
        search_s = timed(lambda: bank.retrieve(query, 20, starts))
        search_temp = torch.cuda.max_memory_allocated() - baseline
        host_bytes = bank.train.numel() * 4 + sum(t.numel() * 4 for t in bank.normalized)
        periods = len(model.periods)

    def train_step():
        opt.zero_grad(set_to_none=True)
        model(query, retrieved).sub(target).square().mean().backward()
        opt.step()

    def val_step():
        with torch.no_grad():
            model(query, retrieved)

    train_step()
    step_s, infer_s = timed(train_step, 20), timed(val_step, 20)
    train_batches = (len(windows(length, "Train")) + BATCH - 1) // BATCH
    val_batches = 4  # 68 Ordinary Val and 3 Cold-Val, independently batched
    fit_s = bank_s + (train_batches + val_batches) * search_s
    fit_s += EPOCH_CAP * (train_batches * step_s + val_batches * infer_s)
    return (length, channels, variant, n, periods, sum(p.numel() for p in model.parameters()),
            n*(length + H)*channels*4, host_bytes, 2*periods*BATCH*n*length*channels,
            search_temp, torch.cuda.max_memory_allocated(), torch.cuda.max_memory_reserved(),
            bank_s, search_s, step_s, infer_s, fit_s)


def main():
    output = Path(__file__).resolve().parent
    rows = []
    for length in LENGTHS:
        for channels in (1, 3):
            for variant in ("full", "B", "D", "F", "I"):
                row = measure(length, channels, variant)
                rows.append(row)
                print(length, channels, variant, round(row[-1], 3), row[11], flush=True)
    emit(output / "RTX3050_RESOURCE_MEASUREMENTS.csv", (
        "L", "channels", "variant", "bank_candidates", "scales", "parameters",
        "materialized_raw_KV_bytes", "actual_persistent_bank_CPU_bytes", "pearson_dot_FLOPs_batch32",
        "search_peak_extra_allocated_B", "overall_peak_allocated_B", "peak_reserved_B",
        "bank_build_s", "retrieval_batch32_s", "cached_adam_step_batch32_s", "cached_eval_batch32_s",
        "projected_fit_s_10_epochs_excluding_io"), rows)


if __name__ == "__main__":
    main()

