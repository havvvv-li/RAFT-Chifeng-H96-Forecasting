# WP17-R1 archive sufficiency and execution-capability review

Date: 2026-11-29
Reviewed main HEAD: 19c83cb5bf567c5dc5185ecbc6fdda275f83180e
Decision: ASSET_SUFFICIENT_WITH_PREFLIGHT_CONDITIONS

## 1. Asset sufficiency

The repository contains the core assets needed for WP17-R1 without a new Fit or source-data regeneration.

- Development data: 02_data/wp17_cpa_v1/PHYS_V31_DEVELOPMENT.npz, 1,418,565 bytes. P0_READONLY_AUDIT_REPORT records SHA256 d160ac1906707dd57b8b6f86cf0df8ece3316da7404240565846a92e9369f0ab and 33,888 development rows: Train 33,024, Context 192, Val 672. No Test payload was read.
- D+S Seed42 and Seed3407 each retain C.pt/V.pt (250,736 bytes each), DEVELOPMENT_PREDICTIONS.npz, MECHANISM_EVIDENCE.npz (11,936,671 / 11,897,515 bytes), RUN_MANIFEST, COMPLETE, logs, metrics, protection and SHA manifest.
- All six WP17 D/D+S/W Fit directories are archived. E0 Seed42 and Seed3407 development prediction NPZs are also archived; E0 checkpoints are not required by the current R1 plan.
- WP17 source is under 07_src/wp17_cpa_v1. Frozen WP15 model, WP14 core/runner/cache/multiscale/retrieval, and WP12 assets code are archived under 07_src/historical.
- P0_SOURCE_IDENTITIES.json contains 27 frozen dependency path identities. The prior P0 receipt verified those hashes and recorded Python 3.10.18, PyTorch 2.2.2+cu121, CUDA 12.1, RTX3050 Laptop GPU.
- Weather fields and units are available in archived assets.py: temperature (degC), humidity (%), pressure (hPa), precipitation (mm/h), ground wind (m/s), direction sin/cos, diffuse radiation (W/m2). Source field identity and hourly repetition are documented.
- CHATGPT_REVIEW_INDEX confirms full mechanism arrays are retained and explicitly states that assets for a separately authorized fixed-C diagnostic are present.

Therefore the archive is materially sufficient for fixed-checkpoint forward diagnostics, strict Q/FiLM interventions, a fixed-C Train-only Probe, and Train-only retrieval support audit. The R1 computations have not yet been executed.

## 2. ChatGPT versus Codex execution

ChatGPT in this conversation can inspect the repository's text, source code, manifests, CSV/JSON outputs; review protocols; independently recompute exported metrics; audit hashes/receipts/leakage tests; and interpret Codex outputs.

This conversation does not have the researcher's local Windows/PyTorch runtime or a command-execution interface to load the private NPZ/PT assets and run the exact pinned model. It therefore cannot complete the real D+S C/V forward, post-projection forward hooks, 32,304-point fixed-C Probe or 32,209-candidate D0-D7 retrieval. Codex in the existing local Windows workspace is required for those computations. ChatGPT should remain the independent scientific reviewer, not be treated as the execution engine.

## 3. Pre-execution clarifications

These are not missing data assets; they are protocol/engineering clarity requirements.

### 3.1 External frozen dependency path
cpa.py imports frozen WP15/WP14 modules through an absolute Windows path under D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/.... The prior P0 receipt verified 27 hashes there, but Codex must re-check current existence and exact hashes before R1. Missing or mismatched dependencies mean BLOCKED; do not silently substitute or modify frozen sources.

### 3.2 Probe timestamp mapping
The fixed-C Probe covers 32,304 unique Train target timestamps t=720…33023. For t<=32928 use window start=t−720, lead=0; for the final 95 timestamps use start=32208, lead=1…95. The CODEX_EXECUTION_PROMPT was corrected to match the protocol and checkpoint taskbook.

### 3.3 Probe control baseline
The current T*-only versus Z comparison is insufficient to isolate extra temporal information because the ColdEncoder receives the full eight-channel state sequence and Z_t may encode the current S_t directly. Compare three Train-only Ridge inputs on identical timestamps: current T*_t (1-D), instantaneous S_t (8-D), and fixed-checkpoint Z_t (12-D). Interpret Z's incremental information beyond S_t, not merely beyond T*.

### 3.4 D7 definition
WP14 retrieval.py's legacy D7 uses a standardized 20-feature temperature-only cold-state summary derived from 6h/24h/72h windows and the future 96-point segment, with negative mean squared distance after Train-only scaling. The R1 taskbook describes a different WP17 480x8 state-sequence D7. Keep them separately labeled (e.g. D7-WP14 and D7-WP17) or freeze the WP17 scalar score and channel weighting before execution. Codex must not invent or tune the score on Cold-Val.

## 4. Recommended route and authorization

1. Do not add any Fit, Seed, Epoch, optimizer or model combination.
2. Codex first performs read-only P0 binding against the current local workspace and exact asset/source hashes.
3. Freeze the Probe control and D7 comparison clarifications.
4. Codex performs P1 fixed-checkpoint diagnostics and P2 Train-only retrieval in the pinned Windows environment.
5. ChatGPT independently reviews exported CSV/JSON/NPZ, figures, tests and SHA receipts.

Current authorization remains NOT_AUTHORIZED for Codex execution, real checkpoint forward and retrieval computation. This review does not authorize execution. No new Fit, backward, optimizer update, checkpoint selection or Final Test access. Final Test remains SEALED.
