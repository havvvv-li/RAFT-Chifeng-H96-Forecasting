# WP17-CPA P0 read-only audit — PASS

Task: WP17-CPA-P0-READONLY-AUDIT-V1.0
Remote input: d2a06c87b42b0cb497f3aca63e87237083c42861
Execution input after non-destructive merge: b5a308bf3d3a0ef285317543c9783bb03ad2ab57

## A — PASS: repository, release and environment
Initial HEAD b64d88be39610c14c16ee1798ca2d7c432b402b4 is preserved at backup/wp17-recovery-b64d88b-20261128 and remains a merge ancestor. Merge conflicts in HANDOFF/RESEARCH_STATUS/CHANGELOG were resolved by retaining the entire remote bytes followed by the exact local-only historical suffix. Original failure report SHA256 remains FAC42029F4E997596ACB4E9770D45EC0785F54DD436678240BB7E46BCCC06C85. No reset, clean, forced push, experiment-directory edits or process termination.

DNS/443/HTTPS in the restricted shell failed (DNS denied, socket permission denied to system proxy). Elevated DNS resolved 20.205.243.166; TCP443 succeeded; HTTPS HEAD returned200. Direct Git timed out. Temporary command-scoped http.proxy=http://127.0.0.1:7897 aligned Git with the system proxy; ls-remote and fetch then succeeded. No persistent config changed, no credentials printed. Elevated Win32_Process query returned no Python processes before this checkpoint. The old CAMPAIGN.lock is preserved; no runner launched.

All eight WP17 source files match d2a06c87 Git blobs after Git CRLF normalization (actual filesystem and remote blob SHA256 both recorded). All 27 frozen release file hashes match RELEASE_BINDING. Environment Python3.10.18, PyTorch2.2.2+cu121, CUDA12.1, RTX3050 Laptop GPU. No dependency installation.

## B — PASS: development identity and temperature
Development NPZ SHA256 d160ac1906707dd57b8b6f86cf0df8ece3316da7404240565846a92e9369f0ab. 33888 rows, Train33024, Context192, Val672; power/weather/calendar shapes 33888x3/8/13. Finite and exactly continuous 15min time through 2022-12-19T23:45. All8256 Train hourly groups have exact four-slot weather copies anchored at global midnight. 32209 windows cover all96 phases.

Temperature channel0 provenance: frozen derive.py maps raw selected fields to weather order; SOURCE_SPLIT_V3_1/freeze_v31.py META identifies source 气温℃ at K, checks header and four-slot equality; INPUT_EVIDENCE.json and historical WP12 WEATHER_ASSET_IDENTITY.md record chifeng1, Asia/Shanghai and native hour mapping. Existing archive evidence is used without opening the annual workbook or Test. Hour labels are valid-time assumptions; source publication/ingestion delays remain unverified, so future weather remains Oracle offline.

## C — PASS: process state support and causal indices
P0_DATA_SUPPORT.csv and P0_STATISTICS.json contain distributions, channel means/SD, positive-P90 and correlations. q10=-13.2555930931257 C; q20=-6.98005281285406 C; hourly mean6.937269001765834 C; SD13.58882259659734 C. Positive P90 I/C24/C48/R72: .4633892206194859/.39877074855187616/.5605679725395871/.23142249794876896. All scales positive and state channels nondegenerate.

State formulas evaluated on global15min indices. Full windows only: first288 rows are warmup for the complete eight-channel state (individual channels retain their own finite support). Encoder input starts at start+336, earliest needed source start+48, last target start+815. 672<=720; all32209 starts in bounds. Direct lag/rolling/U checks at first/last and phase boundaries, D reset/cap, and future-temperature perturbation invariance pass. No padding invented for missing pre-January observations; no such positions enter model state windows.

## D — PASS: continuous severity and training occurrence weights
3092064 supervision occurrences. Global denominator1.24045877391971; normalized mean1, min.8061533531179861, max2.4184600593539582; ESS2569519.384969907, ESS/N .8310045927153858. This is neither near-zero severity nor extreme occurrence collapse. Quantiles, daily frozen-label contributions and Cold-Val/Aux descriptions are in machine-readable outputs. Frozen ledger is used only after severity construction, with no label-derived input or weight. Alpha2 unchanged. All thresholds/scales are Train-only. P0_WEIGHT_DATE_CONTRIBUTION.csv retains all344 dates, allowing contiguous COLD runs to be independently summed; unknown labels retained.

## E — PASS: token indices
Three scales4/16/96 give180/45/8 tokens, total233. Each scale covers720 positions exactly once; last96-scale patch [672,720) has48 valid positions and center695.5. Mean denominator must be48, padding excluded. No model forward. P0_TOKEN_INDEX.csv is the position/mask design contract; fixed sinusoidal encoding can use those actual relative centers.

## F — PASS: E0 identity
Both E0 COMPLETE receipts,14 output SHA values,20 epoch logs and20140 updates/Fit verified. C epochs42:15,3407:6; V epochs42:2,3407:7. Existing C/Val truth/date/Train SD/day/night match development arrays exactly. Seven-day12 protection references and historical selection metadata are retained in P0_CHECKS.json. No checkpoint selection recomputed and no E0 retraining.

## G — PASS: inherited training and analytic resource feasibility
Config width12/dropout.05/batch32/20epochs/AdamW/LR3e-4→3e-5 epochwise cosine/wd1e-4/clip1 matches.1007steps/epoch,20140updates/Fit,120840 for six new Fits. Analytic parameter estimate (to confirm in P1): B0/W28416, D30603 (+2187), D+S35718 (+7302); three token Linear24→12,3 scale embeddings, sharedK/V, threeQ/output projections/gates; DS three causal branches and fusion plus conditionalQ/FiLM. Full float32 attention maps at Batch32/3targets/3heads/96queries/233tokens occupy25767936bytes (~24.57MiB); activation/optimizer workspace is additional. Fits appear feasible on4GiB GPU; precise speed/peak memory require P1's authorized synthetic100–200step benchmark, not P0 model execution. No budget reductions.

## Disposition
P0_PASS. Publish an immutable freeze marker binding the unchanged approved candidate, then enter authorized P1. Real model forward/backward/optimizer updates=0; formal Fits=0; Test payload reads=0. Final Test SEALED. This report does not assert P1 implementation or acceptance.

Failed audit-script run: boolean mask length33888 vs33024 raised IndexError before any model execution; corrected to Train-only raw weights and rerun. No data/protocol changes.
