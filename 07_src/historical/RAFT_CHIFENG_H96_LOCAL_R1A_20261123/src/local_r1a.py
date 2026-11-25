"""LOCAL_RESEARCH_R1A execution policy. No Grant, signing, or production ACL path."""
import csv
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from . import formal_runner as runner
from .authorization import FILES, no_duplicates, reject_json_constant
from .data import DOMAINS
from .phys import LABEL_SHA, PHYS_SHA
from .r1a_campaign import _execute_campaign, roster

MODE = "LOCAL_RESEARCH_R1A"
ACCOUNT = r"ZAOLI\fudih"
SID = "S-1-5-21-3037486414-865036435-489220888-1001"
PYTHON = Path(r"D:\ProgramData\anaconda\envs\pytorch\python.exe")
RUNS = Path(r"D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_RUNS")
APPROVAL_NAME = "LOCAL_R1A_APPROVAL.json"
APPROVAL_ID = "researcher-local-r1a-20261123"
BASE_ZIP_SHA = "41c79a30cdaac34247127435e6bef1a1e80a2a6ea0b02a130f4f5dd32419fb52"
EXPECTED_DOMAINS = {"Train": (0, 263), "Ordinary Val": (263, 331), "Cold-Val": (331, 334)}
ARTIFACTS = (*FILES, "src/local_r1a.py", "LOCAL_R1A_BATCH_ENTRY.py",
             "deploy/Run-LocalResearchR1A.ps1", "protocol/LOCAL_R1A_EXECUTION_ERRATA.md")


def current_identity():
    if sys.platform != "win32" or Path(sys.executable).resolve() != PYTHON.resolve():
        raise PermissionError("Use the designated Windows Python interpreter")
    if ctypes.windll.shell32.IsUserAnAdmin():
        raise PermissionError("Use the researcher's ordinary non-elevated PowerShell")
    raw = subprocess.check_output(
        [r"C:\Windows\System32\whoami.exe", "/user", "/fo", "csv", "/nh"],
        text=True, encoding="oem",
    )
    (account, sid), = list(csv.reader(raw.strip().splitlines()))
    if account.casefold() != ACCOUNT.casefold() or sid != SID:
        raise PermissionError("Windows account and SID do not match the researcher approval")
    return {"account": account, "sid": sid}


def approved_scope():
    return {
        "mode": MODE, "approval_id": APPROVAL_ID,
        "approved_by": ACCOUNT, "windows_sid": SID, "approval_date": "2026-11-23",
        "protocol_version": "V1.4.1", "research_errata": "WP8-E1",
        "execution_errata": "LOCAL-R1A-E1", "base_release_zip_sha256": BASE_ZIP_SHA,
        "stage": "R1-A", "scope": "development_fit_and_checkpoint_no_final_test",
        "selection": {}, "target_view": "historical_label_phys",
        "phys_sha256": PHYS_SHA, "label_sha256": LABEL_SHA,
        "development_dates": ["2022-01-01", "2022-11-30"],
        "partition_day_bounds": {k: list(v) for k, v in EXPECTED_DOMAINS.items()},
        "output_directory": str(RUNS),
    }


def preflight(root):
    """Check the local approval, current identity, approved paths and development bytes."""
    identity = current_identity()
    approval_path = root / APPROVAL_NAME
    if approval_path.resolve() != approval_path:
        raise PermissionError("Local approval must not be redirected")
    raw = approval_path.read_bytes()
    approval = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                          parse_constant=reject_json_constant)
    scope = approved_scope()
    if (type(approval) is not dict or set(approval) != {*scope, "fit_ids", "artifacts"}
            or any(approval[key] != value for key, value in scope.items())):
        raise PermissionError("Local approval differs from the researcher-approved scope")
    artifacts = approval["artifacts"]
    if type(artifacts) is not dict or set(artifacts) != set(ARTIFACTS):
        raise PermissionError("Local artifact hash index is incomplete or out of scope")
    for name, checksum in artifacts.items():
        file = root / name
        if file.resolve() != file or runner.file_digest(file) != checksum:
            raise PermissionError(f"Frozen local artifact differs: {name}")
    tasks = roster(root)
    if (len(tasks) != 48 or len(set(tasks)) != 48 or approval["fit_ids"] != tasks
            or DOMAINS != EXPECTED_DOMAINS):
        raise PermissionError("The R1-A task roster or development partitions differ")
    if RUNS.resolve() != RUNS or root == RUNS or root in RUNS.parents or RUNS in root.parents:
        raise PermissionError("Local runs directory must be independent and unredirected")
    if RUNS.exists() and not RUNS.is_dir():
        raise PermissionError("Local runs path is not a directory")

    # The existing loader reads only the two approved fixed development paths.
    # Its hash, schema and date checks reject extra dates or redirected assets.
    power, strata = runner.load_development_snapshot()
    approval_hash = sha256(raw).hexdigest()
    binding = {"phys_sha256": PHYS_SHA, "label_sha256": LABEL_SHA,
               "artifacts": artifacts, "target_view": "historical_label_phys",
               "execution_mode": MODE, "approval_sha256": approval_hash, "executor_sid": identity["sid"]}
    record = {"execution_mode": MODE, "approval_id": APPROVAL_ID, "approval_sha256": approval_hash,
              "executor": identity, "preflight_utc": datetime.now(timezone.utc).isoformat()}
    return tasks, power, strata, binding, record


def campaign(root, *, preflight_only=False):
    tasks, power, strata, binding, record = preflight(root)
    if preflight_only:
        return {**record, "fit_count": len(tasks), "phys_sha256": PHYS_SHA,
                "label_sha256": LABEL_SHA, "target_slots": len(power),
                "runs": str(RUNS), "mode": "no_training_preflight"}

    RUNS.mkdir(exist_ok=True)
    def execute(task):
        receipt = {**record, "task_started_utc": datetime.now(timezone.utc).isoformat()}
        return runner._run_verified_fit(RUNS, task, power, strata, binding, receipt)

    return _execute_campaign(tasks, RUNS, binding, record, execute)

