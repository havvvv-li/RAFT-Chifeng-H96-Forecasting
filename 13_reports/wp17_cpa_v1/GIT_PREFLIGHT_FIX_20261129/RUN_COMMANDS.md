# WP17 Git preflight repair: current human commands

Release SHA256: b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a

Old release f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d is superseded for launch. Formal and resume have NOT been executed by Codex. Current observed failure was before Fit; use formal for first launch.

## formal

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode formal -HumanLaunch -ReleaseSha256 b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a
```

## resume

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode resume -HumanLaunch -ReleaseSha256 b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a
```

## status

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp17_cpa_v1\Run-WP17.ps1" -Mode status
```
