# WP17-CPA V1.0 engineering acceptance

Task: WP17-CPA-P1-ENGINEERING-READY-V1.0
Input: 9658216940e516d80bb280f69a066b7ca7446659 (P0 PASS, pushed and remotely read back).
Status: ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO.

## Implementation
cpa.py retains the original frozen B0 module graph and heads. D adds180+45+8 tokens, valid-length partial-patch means, scale embeddings and sinusoidal actual-center/lead position encodings, shared K/V, three independent3-head queries and gated pre-head context. D+S includes all three causal depthwise TCN branches, normalized eight-channel480-position input,96-position Z, target-specific conditional Query and bounded zero-initialized FiLM. W calls original B0 unchanged and uses only globally normalized continuous severity point MSE. No retrieval, residual prediction correction, extra loss, extra seed or Fit.

process.py constructs all features on absolute15min indices. Fit statistics use only Train and preserve NaN warmup outside valid windows; P1 read-only indexing independently matches P0 statistics over every phase and all seven validation windows. No real data model forward was used.

campaign_wp17.py provides fixed20epoch/32209window/1007step/20140update contracts, original seed*100000+epoch sample permutation and epochwise cosine, atomic LAST, exact Python/NumPy/Torch/CUDA RNG and optimizer restoration, earliest independent V/C slots, finite checks, exclusive Windows lock, source/config/data/environment fingerprints and verified completion hashes. Status reports saved epoch/update counts, output integrity, owner metadata and live lock. Resume skips verified complete Fits and replays any interrupted epoch from LAST; it never changes identity. Ctrl+C in the owner terminal is the stop procedure. No unattended startup.

Evaluation retains inherited seven-day12-item protection and raw V/C metrics, adds PV day/night/transition/boundary views, bias/ramp-direction/valley/tail summaries, fixed physical severity strata for Val/Cold-Val/Aux, two causal persistence baselines, complete paired same-seed metric tables and two-seed mean/sampleSD. P90/P95 ramp-tail thresholds retain the old WP15 descriptive truth-domain convention; they are not new training or checkpoint thresholds. No automatic combination or scientific winner is declared.

Saved mechanism arrays include per-day/per-head/per-target attention, contexts and hidden deltas, Z, Query changes, gamma/beta, independent Query/FiLM zero/reverse-time sensitivity, and final-epoch Train-only OLS probe sufficient statistics. Summaries derive attention entropy, scale contribution, actual-center lag distributions and severity-dependent attention. These describe model dependence, not weather causality. Probe training uses repeated Train-window occurrences and has no independent-event claim.

figures.py is independent of training. Formal per-Fit plots include all seven dates/three targets, E0 and causal baselines, all five Cold-Val dates, ramps, PV projections, convergence, process/attention/FiLM/probe and12-item protection; batch plots pair both seeds. Full numerical arrays are retained beyond display averages. Formal figures are300dpi; synthetic previews160dpi and explicitly SYNTHETIC. Formal prediction plots remain PENDING_FIT.

## Validation and resource scope
TEST_MATRIX.csv, TEST_MATRIX.json, RUNNER_INTEGRATION.json and DEVELOPMENT_INDEX_AUDIT.json preserve evidence. Both seeds have tensor-identical B0 and shared-D initialization; all conditional branches and attention/FiLM parameters receive finite nonzero synthetic gradients. Tests cover all96 phases, lag/rolling/reset/recovery boundaries, causal perturbations, partial patches, occurrence weights and batch invariance, exact interrupted optimizer/RNG restoration, duplicate lock rejection, earliest-slot ties, nonfinite rejection, prediction exports, metrics,12-item protection and path interventions. Runner primitives and integration use2 synthetic epochs with Batch32 and tail17, not a claim to have executed20 real epochs. Three full Batch32 synthetic benchmarks use100steps each. No real model execution.

Measured parameters: D30603, D+S35718, W28416. Synthetic benchmark fields record actual step times and GPU allocated/reserved peaks; validation, diagnostic/probe, disk and plotting overhead are additional. CPU peak training RAM was not measured; reserve at least2GiB free host memory and an8hour operating window. Resource estimates are preparation budgets, not completed-run timings. No model size, batch, epoch or Fit reductions.

## Release and commands
08_configs/wp17_cpa_v1 contains RUN_CONFIG, six-Fit INITIALIZATION_IDENTITIES, source/environment/frozen-asset RELEASE_MANIFEST and templates. RUN_COMMANDS.md contains the one human-only launch plus status/resume. Manifest SHA is a required literal argument; a modified source/data/environment or absent acceptance blocks startup. The script defaults to status. Codex did not run formal/resume.

## Failures and corrections
P0 first audit run had a Train/development boolean-mask length mismatch and was corrected. A PowerShell-to-Python journal pipe encoding attempt failed and was replaced with explicitUTF8 file writes. Initial Python integration import encountered WP17/frozen runner module-name collision; WP17 entry was renamed campaign_wp17.py, preserving frozen files. A synthetic plot preview initially had an empty probe panel and ephemeral fixture path; the integrated Train-only synthetic probe and retained single synthetic input container corrected both. All relevant affected tests were rerun. No protocol change or frozen-file edits.

## Permissions and limits
Formal six Fits are not authorized for Codex execution and have not started. Real Train/Val model forward/backward/optimizer updates=0; Final Test payload reads=0, SEALED. Formal metrics/curves depend on the researcher manual run. Full real-run walltime and scientific gains are unknown. This acceptance covers engineering and synthetic tests, not research efficacy. Output Commit is the actual later Git commit; remote verification is recorded separately.

Additional recorded failures: adding the Train occurrence-weight histogram initially introduced an invalid inline compound-if; it was corrected and the affected integration test rerun. A compile-only check accidentally used the shell default Python3.5.3 and rejected valid Python3.10 syntax; all final compilation and runtime checks use the pinned Python3.10.18 environment. No real model or frozen asset changes occurred.

