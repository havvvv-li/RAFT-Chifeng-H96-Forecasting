"""Export protocol indices and exhaustive support audits without using power values."""
import csv
from pathlib import Path

import numpy as np

from src.data import DOMAINS, H, LENGTHS, memory_starts, timestamp, windows


def emit(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def stamp(slot):
    return timestamp(slot).isoformat(timespec="minutes")


def run(output):
    out = Path(output)
    samples, candidates, summaries, audits = [], [], [], []
    for length in LENGTHS:
        keys = memory_starts(length)
        n = len(keys)
        footprint = length + H
        for k in keys:
            candidates.append((length, k, stamp(k), stamp(k + length), stamp(k + footprint)))
        for domain, (lo, hi) in DOMAINS.items():
            split_windows = windows(length, domain)
            source = "protocol_only_no_Cold-Val_asset_access" if domain == "Cold-Val" else "verified_development_grid"
            summaries.append((length, domain, len(split_windows), hi - lo - len(split_windows),
                              "insufficient_start_history" if len(split_windows) < hi - lo else "",
                              stamp(split_windows[0].start), stamp(split_windows[0].target),
                              stamp(split_windows[-1].end - 1), n, source))
            for w in split_windows:
                samples.append((length, domain, stamp(w.target), w.start, stamp(w.start),
                                stamp(w.target - 1), stamp(w.end - 1), source))
                kk, vv = keys + length, keys + footprint
                key_q = (keys < w.target) & (w.start < kk)
                val_q = (kk < w.target) & (w.start < vv)
                key_y = (keys < w.end) & (w.target < kk)
                val_y = (kk < w.end) & (w.target < vv)
                any_overlap = key_q | val_q | key_y | val_y
                if domain == "Train":
                    lower = max(0, w.start - footprint + 1)
                    upper = min(n, w.start + footprint)
                    official = (keys >= lower) & (keys < upper)
                    assert np.array_equal(any_overlap, official)
                    blocked = upper - lower
                else:
                    lower, upper, blocked = "", "", 0
                    assert not np.any(key_y | val_y)
                audits.append((length, domain, stamp(w.target), w.start, n, lower, upper,
                               int(key_q.sum()), int(val_q.sum()), int(key_y.sum()), int(val_y.sum()),
                               blocked, n - blocked))
    emit(out / "H96_SAMPLE_INDEX.csv", ("L", "domain", "target_start", "query_start_slot",
         "query_start", "origin_inclusive", "target_end_inclusive", "evidence"), samples)
    emit(out / "MEMORY_BANK_INDEX.csv", ("L", "train_key_start_slot", "key_start",
         "key_end_exclusive_value_start", "value_end_exclusive"), candidates)
    emit(out / "DATA_WINDOW_AUDIT.csv", ("L", "domain", "legal_days", "excluded_days",
         "exclusion", "first_query_start", "first_target_start", "last_target_end_inclusive",
         "train_memory_candidates", "evidence"), summaries)
    emit(out / "RETRIEVAL_OVERLAP_AUDIT.csv", ("L", "domain", "target_start", "query_start_slot",
         "pairs_examined", "mask_start_candidate", "mask_stop_exclusive", "key_query_overlaps",
         "value_query_overlaps", "key_target_overlaps", "value_target_overlaps",
         "blocked_candidates", "eligible_candidates"), audits)
    print("samples:", len(samples), "bank rows:", len(candidates),
          "examined pairs:", sum(item[4] for item in audits))


if __name__ == "__main__":
    run(Path(__file__).resolve().parent)

