"""One R1-A campaign with explicit restart rules and an append-only invocation log."""
import csv
from datetime import datetime, timezone
import json
from uuid import uuid4

from . import formal_runner as runner
from .authorization import fit_id, load_preflight, read_json
from .plan import stage_a, select_lengths


def roster(root):
    with (root / "audit/R1_TASK_REGISTRY.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = [r for r in csv.DictReader(stream) if r["stage"] == "R1-A"]
    observed = [f'{r["mode"]}:{r["L"]}:{r["m"]}:{r["seed"]}:full' for r in rows]
    expected = [fit_id(fit) for fit in stage_a()]
    if observed != expected or any(r["action"] != "fit" or r["track"] != "O/C" for r in rows):
        raise ValueError("R1-A register differs from the locked 48-fit schedule")
    return expected


def verified_result(fit_root, task, binding):
    record = fit_root / "TASK_RECEIPT.json"
    if record.resolve() != record or not record.is_file():
        raise ValueError(f"{task}: missing or redirected task receipt")
    receipt = read_json(record)
    if (receipt.get("status") != "complete" or receipt.get("fit_id") != task
            or receipt.get("stage") != "R1-A" or receipt.get("binding") != binding):
        raise ValueError(f"{task}: existing receipt is failed, incomplete or incompatible")
    hashes = receipt.get("outputs_sha256")
    if not isinstance(hashes, dict) or set(hashes) != set(runner.OUTPUT_NAMES):
        raise ValueError(f"{task}: invalid result hash index")
    for name, expected in hashes.items():
        path = fit_root / name
        if path.resolve() != path or not path.is_file() or runner.file_digest(path) != expected:
            raise ValueError(f"{task}: missing, modified or redirected result {name}")
    with (fit_root / "CHECKPOINT_METRICS.json").open(encoding="utf-8") as stream:
        report = json.load(stream)
    return report, runner.file_digest(record)


def selection_audit(metrics):
    from statistics import fmean
    summary = {}
    for fit, scores in metrics.items():
        for track in ("O", "C"):
            values = summary.setdefault(f"{fit.mode}/{track}", {}).setdefault(fit.length, [])
            values.append(scores[track])
    means = {group: {length: fmean(scores) for length, scores in lengths.items()}
             for group, lengths in summary.items()}
    try:
        selected, _ = select_lengths(metrics)
    except ValueError as error:
        return {"status": "selection_requires_review", "detail": str(error),
                "mean_mse_by_mode_track_length": means}
    return {"status": "candidate_lengths_selected", "L_by_mode_and_track": {
            f"{mode}/{track}": length for (mode, track), length in selected.items()},
            "mean_mse_by_mode_track_length": means}


def campaign(grant_id, root):
    tasks = roster(root)
    grant = load_preflight(grant_id, root, "R1-A", tasks[0])
    runner.require_r1a_grant(grant)
    return _execute_campaign(tasks, runner.RUNS_ROOT, runner.output_binding(grant),
                             {"grant_id": grant_id},
                             lambda task: runner.run_signed_fit(grant_id, "R1-A", task, root))


def _execute_campaign(tasks, runs, expected, authorization_record, execute_fit):
    if runs.resolve() != runs or not runs.is_dir():
        raise PermissionError("Provision the protected runs directory")
    logs = runs / "_campaign_logs"
    if logs.resolve() != logs:
        raise PermissionError("Campaign logging path must not be redirected")
    logs.mkdir(exist_ok=True)
    session = "r1a-" + uuid4().hex

    with (logs / (session + ".jsonl")).open("x", encoding="utf-8") as log:
        def event(action, **fields):
            entry = {"time_utc": datetime.now(timezone.utc).isoformat(), "event": action, **fields}
            log.write(json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n")
            log.flush()
            print(action, fields.get("fit_id", ""), flush=True)

        event("campaign_start", **authorization_record, fit_count=len(tasks))
        metrics, receipts = {}, {}
        for task in tasks:
            dest = runs / task.replace(":", "__")
            try:
                if dest.resolve() != dest:
                    raise ValueError("Task output path is redirected")
                if dest.exists():
                    report, receipt_sha = verified_result(dest, task, expected)
                    event("verified_skip", fit_id=task, receipt_sha256=receipt_sha)
                else:
                    event("fit_start", fit_id=task)
                    execute_fit(task)
                    report, receipt_sha = verified_result(dest, task, expected)
                    event("fit_complete", fit_id=task, receipt_sha256=receipt_sha)
                receipts[task] = receipt_sha
                metrics[runner.fit_from_id(task)] = {
                    track: report["slots"][track]["scores"][track] for track in ("O", "C")}
            except Exception as error:
                event("stopped_for_review", fit_id=task, error_type=type(error).__name__, detail=str(error))
                raise
        audit = selection_audit(metrics)
        path = logs / (session + "_R1A_SELECTION_AUDIT.json")
        runner.write_record(path, {**authorization_record, "completed_fits": len(tasks),
                                  "receipts_sha256": receipts, "selection": audit})
        event("campaign_complete", selection_status=audit["status"],
              selection_audit=path.name, selection_audit_sha256=runner.file_digest(path))
    return path

