# WP17 results: ChatGPT review entry

Status: SIX_FITS_COMPLETE / RESULTS_ARCHIVED / SCIENTIFIC_REVIEW_REQUIRED. Final Test SEALED.

## Read in order
1. AUDIT_RECEIPT.json and FIT_COMPLETION_AND_SELECTION.csv: six exact IDs,120 epochs,120840 updates, V/C epochs, all original completion output/figure hashes verified.
2. INDEPENDENT_SUMMARY.json: C Cold-Val raw nMSE recomputed from archived pointwise CSV, not model inference.
3. INDEPENDENT_METRICS.csv: all eight models, both slots, three projections, seven dates, Cold-Val/Aux/Val, target/segment errors and ramps.
4. ALL_MODELS_SEVERITY_STRATA.csv: E0 included under identical saved state/severity masks. PROCESS_STATE_AND_SEVERITY.csv retains unclipped physical-state channels for continuous analyses; saturated S strata must not be treated as adequate multi-level generalization evidence.
5. POINTWISE_ALL_MODELS.csv:32,256 records, E0/D/DS/W x2seeds x2slots x7dates x96leads x3targets, with truth/raw/nonnegative/night_projected/day/night/TrainSD. Truth/dates/scales/masks match same-seed E0 exactly. Residual is raw minus truth.
6. METRICS_LONG.csv and parent PAIRED_METRICS_LONG.csv / PAIRED_METRICS_SUMMARY.csv retain original detailed metrics/pair comparisons. Independent tables provide E0 comparable metrics without requiring a binary reader.
7. SAVED_SENSITIVITY_RECOMPUTED.csv and MECHANISM_ARRAY_INDEX.csv; original MECHANISM_EVIDENCE.npz and MECHANISM_SUMMARY.json in each fit directory retain full per-head/per-day tensors, not only display averages.
8. FIGURE_MANIFEST.csv points to all per-fit plots; ../PAIRED_SUMMARY.json and ../../../../../../../12_figures/wp17_cpa_v1/BATCH/ contain batch comparisons. Resolve every figure's output_paths from repository root. Original manifest source_result_paths may use original absolute Windows locations; strip the repository root prefix to resolve archived artifacts.

## Recompute without inference
From repo root, run the pinned Python3.10 executable with -B 07_src/wp17_archive/recompute_review.py. It needs only the archived CSVs and NumPy, performs no checkpoint loading, training or inference. archive_results.py verifies original SHA/log/selection bindings and builds text exports; its development input source is the original frozen path, with a SHA-identical standalone copy archived at 02_data/wp17_cpa_v1/PHYS_V31_DEVELOPMENT.npz for future reproduction. No annual workbook/Test payload archived or read.

## Complete asset map
All six fit directories retain C.pt/V.pt/LAST.pt, RUN_MANIFEST, COMPLETE, logs, NPZ predictions, full mechanism NPZ, metrics, protection and figure hashes. Small WP17 weights are ordinary Git blobs so connectors can download actual bytes; no LFS pointer substitutes. E0 prediction/weights already reside under 10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1/assets/WP15B-V12-E0-S{42,3407}/. Existing source/config/release/protocol/P0/environment remain at their canonical paths. ARTIFACT_MANIFEST.csv and SHA256_MANIFEST.txt provide identities. Locks and stale OWNER process metadata are non-scientific runtime files, deliberately excluded; no scientific output removed.

## Known interpretation limits (not missing archive files)
The saved online epoch20 probe used evolving/dropout-on encoder parameters and is not a fixed C-checkpoint Train-only probe. Saved zero-Z passes biased Linear layers and is not strict path-off; reverse-time is not random shuffle. No new real encoding/inference is performed by this archive task. Assets needed for a separately authorized fixed-C diagnostic are retained, but such a new calculation is not falsely declared complete. Attention scale mass must account for180/45/8 tokens. Cold-Val is one continuous five-day holdout, Aux only two days. No independent-event significance or weather causality claims. No new model combinations/Fits authorized here.

## Numerical results for review
|Arm|Seed42 C Cold nMSE|Seed3407|Mean|
|---|---:|---:|---:|
|E0|0.104789445|0.112956303|0.108872874|
|D|0.110082879|0.116295012|0.113188946|
|D+S|0.131606257|0.150210720|0.140908489|
|W|0.116543558|0.108586649|0.112565104|

Guard failures per fit: WP17CPA-V1-D-S42: 1/12, WP17CPA-V1-D-S3407: 2/12, WP17CPA-V1-DS-S42: 10/12, WP17CPA-V1-DS-S3407: 8/12, WP17CPA-V1-W-S42: 2/12, WP17CPA-V1-W-S3407: 0/12. W is mixed across seeds; only W3407 passes all12 guards. These numbers do not support automatic new-model promotion or DS+W combination; ChatGPT should independently review dynamics, masks and mechanisms. Negative findings are retained.

No prediction efficacy claim is inferred from engineering completion. Archive script first used repeated NPZ member decoding and was stopped (archive process only), cached decoding fixed the inefficiency; original outputs were never modified.
