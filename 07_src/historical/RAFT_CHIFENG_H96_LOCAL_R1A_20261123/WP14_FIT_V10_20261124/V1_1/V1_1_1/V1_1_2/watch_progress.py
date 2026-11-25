
"""Read-only progress for the fixed WP14-FIT batch."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "manual_formal_runs_v112"


def read_json(path):
    try:
        with path.open(encoding="utf-8-sig") as stream:
            return json.load(stream)
    except (OSError, ValueError):
        return {}


def completed_epochs(path, limit):
    last = 0
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                epoch = int(row["epoch"])
                updates = int(row["optimizer_updates"])
                float(row["O_normalized_mse"])
                float(row["C_normalized_mse"])
                if 1 <= epoch <= limit and updates == epoch * 764:
                    last = max(last, epoch)
    except (OSError, ValueError, TypeError, KeyError, csv.Error):
        pass  # A writer may be replacing the CSV. Retry on the next refresh.
    return last


def progress(tasks, previous):
    done = 0
    epochs = 0
    pending = []
    for fit in tasks:
        name, limit = fit["fit_id"], int(fit["epochs"])
        folder = RUNS / name
        receipt = read_json(folder / "COMPLETE.json")
        if receipt.get("identity", {}).get("row", {}).get("fit_id") == name:
            done += 1
            epochs += limit
        else:
            count = max(previous.get(name, 0), completed_epochs(folder / "EPOCH_LOG.csv", limit))
            previous[name] = count
            epochs += count
            pending.append((name, count, limit, folder.is_dir()))
    total = sum(int(fit["epochs"]) for fit in tasks)
    base = f"Fits {done}/{len(tasks)} | Epochs {epochs}/{total} ({epochs / total:.1%})"
    if not pending:
        selected = read_json(RUNS / "SELECTION.json").get("selected")
        return base + (f" | Selection: {selected}" if selected else " | Batch report pending"), bool(selected)
    name, count, limit, exists = pending[0]
    suffix = "report pending" if count == limit else "awaiting first record" if exists and not count else ""
    return f"{base} | Next incomplete: {name} {count}/{limit} {suffix}".rstrip(), False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Print a single snapshot")
    args = parser.parse_args()
    with (ROOT / "B0_B1_B2_TASK_REGISTRY.csv").open(encoding="utf-8-sig", newline="") as stream:
        tasks = list(csv.DictReader(stream))
    previous = {}
    try:
        while True:
            line, finished = progress(tasks, previous)
            if args.once:
                print(line)
                return
            width = max(20, shutil.get_terminal_size((110, 25)).columns - 1)
            print("\r" + line[:width].ljust(width), end="", flush=True)
            if finished:
                print()
                return
            time.sleep(5)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
