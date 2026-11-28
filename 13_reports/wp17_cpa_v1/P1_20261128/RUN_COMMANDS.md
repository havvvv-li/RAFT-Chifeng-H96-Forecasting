# WP17 manual commands

Release SHA256: f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d

Only the researcher runs formal/resume; Codex has not run either.

Formal, exactly six fits in registry order:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode formal -HumanLaunch -ReleaseSha256 f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d
```

Read-only status (checks output hashes, committed epoch and exclusive lock):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode status
```

Resume the same six identities; verified complete fits skipped, incomplete fit resumes the last atomic epoch including RNG/optimizer:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode resume -HumanLaunch -ReleaseSha256 f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d
```

Stop in the owning terminal with Ctrl+C. An interrupted epoch replays from the previous committed LAST. Do not delete locks, checkpoints or partial evidence, and do not kill unrelated Python processes. Status shows recorded owner PID separately from the live exclusive lock. Keep ~8 hours available and at least 2 GiB free host memory; host peak RAM is an estimate, not a measured training peak. Synthetic GPU peaks and timing are in SYNTHETIC_BENCHMARK.json. Validation/diagnostic/probe/checkpoint and figures add overhead to the training-only estimate.
