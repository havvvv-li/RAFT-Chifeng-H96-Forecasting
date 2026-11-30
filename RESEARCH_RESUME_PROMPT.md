# CURRENT ACTIVE OVERLAY · 2026-12-01 · HRET V1.2.0八图集成绘图工作包

Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.2.0-20261201
Input main HEAD: 32a0e64d8a63a44364963990da0a6c218488801d
Status: WORKPACKAGE_FROZEN / READY_FOR_CODEX / EXECUTION_PENDING.

V1.2.0 work package: `06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.2.0-20261201/`
F01–F06 fully inherit V1.1.0. F07 adds WP15-A Cold-Val continuous 3-day PV (truth+B0+B2, Seed0/C preferred, all dates 2022-11-28/29/30). F08 adds WP15-A Ordinary-Val continuous 5–7-day predictions only if already-archived pointwise outputs exist; otherwise N/A, no new Forward.

Codex instruction is a lightweight core plotting task. No Fit/training/Forward/new prediction/retrieval recomputation/Top-K reorder/Final Test access/LFS download; no full-repository audit, complex synthetic framework or unrelated cleanup. Cross-Seed examples are non-paired representative cases and must retain source mapping. WP10/WP14 retrieval-only evidence is separate from WP15-A end-to-end prediction curves. Final Test SEALED.

Decision: 05_decisions/2026-12-01_HRET_V1.2.0_EIGHT_FIGURE_PACKAGE_APPROVAL.md
Journal: 04_journal/2026/12/2026-12-01/ChatGPT/HRET-V1.2.0-EIGHT-FIGURE-PACKAGE-CREATION-20261201.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET V1.2.0工作包建立状态核对

Input main HEAD: f2ff02694bce7c864e92dbb40e15880316e5106a
Status: PREVIOUS_REPLY_NOT_ARCHIVED / V1.2.0_NOT_CREATED / CODEX_NOT_AUTHORIZED.

The previous assistant reply supplied only a draft lightweight eight-figure Codex prompt and explicitly stated it had not been written to GitHub. A recursive main tree check confirms there is no V1.2.0 work-package directory. Therefore the previous reply was not archived and HRET V1.2.0 has not yet been created.

Current basis: V1.0.1 F01-F04 figures complete; V1.1.0 F01-F06 design/work package archived, execution pending; integration review f2ff02694bce7c864e92dbb40e15880316e5106a recommends preserving all six mechanism figures and adding WP15-A forecast figures F07/F08. This status note does not itself create V1.2.0 or authorize Codex execution.
Decision: 05_decisions/2026-11-30_HRET_V1.2.0_PACKAGE_CREATION_STATUS.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/HRET-V1.2.0-PACKAGE-CREATION-STATUS-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET图件任务整合审阅与指令纠正

Input main HEAD: d0115a7c362c5eb5c73ea3b3fe24494c06f59716
Status: SOURCE_REVIEW_COMPLETE / INTEGRATED_PLAN_PROPOSED / NO_CODEX_EXECUTION_AUTHORIZED.

The prior assistant's six-figure prompt was not committed and did not read/derive from the archived V1.1.0 work package. It incorrectly reassigned F05/F06 to forecast curves, omitting the already-approved mechanism figures.

Historical status:
- V1.0.1 F01-F04: actual figures complete and archived; do not overwrite.
- V1.1.0 F01-F06: design/work package archived, execution still pending. Preserve exact meanings:
  F01 Top-20 dual timeline + zoom;
  F02 D4-PV retrieval-only dumbbell/dot plot + all three daily RMSE outcomes;
  F03 D4-PV support heatmap;
  F04 WP10 Multi Value-correlation and dispersion heatmaps + Key–Value scatter;
  F05 Top-20 future Value candidate trajectories (not end-to-end prediction);
  F06 same-day D4-PV/D4-Wind support structure comparison (LFS local only; summary fallback).
All Chinese, captions below, varied academic chart forms, PNG300dpi+SVG.

Recommended integration: preserve F01-F06 and add:
- F07 WP15-A Cold-Val true 3-day B0 vs B2 PV prediction curve; use existing saved outputs only, keep all three dates.
- F08 WP15-A Ordinary-Val true 5–7-day forecast curve, only if archived pointwise outputs exist; no new Forward if absent.
Prefer same-seed paired arms. Cross-seed representative examples are allowed only as non-paired showcase; keep seed/source mapping internally. Do not splice non-contiguous dates or switch seed within a continuous line. Keep WP10/WP14 mechanism evidence separate from WP15-A end-to-end forecast evidence.

This is an integrated proposal, not a frozen execution task. No new Codex instruction or drawing authorization yet. No training/Fit/forward/new prediction/retrieval recomputation/Test access. Final Test SEALED.
Decision: 05_decisions/2026-11-30_HRET_FINAL_FIGURE_PACKAGE_INTEGRATION_REVIEW.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/HRET-FIGURE-PACKAGE-INTEGRATION-REVIEW-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT多日预测曲线展示策略审阅

Input main HEAD: 08f5eb2191fa0ae1874367544ae176a19edbf20c
Task: RAFT-MULTIDAY-FORECAST-CURVE-PRESENTATION-REVIEW-20261130
Status: PRESENTATION_STRATEGY_RECORDED / NO_NEW_CODEX_TASK_AUTHORIZED.

WP15-A candidate audit remains complete at commit 08f5eb2191fa0ae1874367544ae176a19edbf20c. It found two PV examples (2022-11-28 and 2022-11-30), Seed 0, C slot, B0 vs B2; these are different trained arms' C checkpoints, not same-checkpoint retrieval intervention. Cross-Seed aggregate results do not support stable retrieval gains.

New presentation preference: favor continuous 5–7-day validation windows for smoother overview; allow selecting representative runs across Seeds, and Seed labels may be omitted from the plot face. Preserve all Seed/source identities in captions or internal index/manifest. Prefer same-Seed B0/B2 pairs; if choosing different Seeds for stronger visual contrast, label internally as non-paired representative cases, not strict retrieval effect. Never switch Seeds within a single continuous curve or splice noncontiguous dates into a seemingly natural continuous trajectory.

Frozen Cold-Val is 3 days only; it cannot supply a genuine continuous 5–7-day Cold-Val curve. Suggested next-stage figure plan: (A) continuous 3-day Cold-Val; (B) continuous 5–7-day Ordinary-Val, clearly distinguished. Longer windows improve visual context but do not erase peak/trough errors; consider a residual panel or inset.

This is a recorded proposal only. No new Codex work is authorized yet. No training/Fit/forward/new predictions/retrieval recomputation/Test access. Final Test SEALED.
Decision: 05_decisions/2026-11-30_RAFT_MULTIDAY_FORECAST_CURVE_PRESENTATION_STRATEGY.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-MULTIDAY-FORECAST-CURVE-PRESENTATION-REVIEW-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · 曲线候选筛选完成（V1.0.1轻量）

Task RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130；Input d4efc519f1c066b5bf9171ba65dd2729eb410895；状态 CANDIDATES_READY / WAITING_FOR_RESEARCHER_SELECTION。
WP15-A现存Seed0 C槽PV已提供11-28/11-30两组B0无检索与B2检索真实预测对比；B1已检查替代项保留表中。报告/候选表/选中曲线/Receipt：13_reports/curve_candidate_audit/20261130/；两张预览：12_figures/curve_candidate_audit/20261130/。同Seed不同模型各自C槽，非同Checkpoint干预；跨Seed整体并无稳定优势。未检查WP10/WP15-B/WP17，未穷举Seed或日期，未新增测试/通用框架。Fit/训练/推理/新预测/检索重算/Test访问均0，Final Test SEALED。当前已停止，等待研究者与ChatGPT选择，不制作最终六图/七图。Output Commit见Git实际回执。

---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT预测曲线候选审计轻量执行接续

Current main baseline: c9357cd4e084b170986c696f284f34f31d37d4a4
Task ID: RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Active prompt: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CODEX_EXECUTION_PROMPT.md
Scope refinement: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/EXECUTION_SCOPE_REFINEMENT_V1.0.1.md

Execute only the core candidate search:
1. WP15-A B0 (no retrieval) vs B1/B2 (retrieval), existing pointwise predictions first.
2. WP10 only if WP15-A has no usable pointwise paired outputs.
3. WP15-B only as a no-retrieval reference if needed; it is not a retrieval experiment.
Skip WP17 by default.

Find 1–2 valid candidates and create a concise report/table plus up to two previews. Avoid exhaustive scans, broad governance rereads, generic scripts, synthetic tests, and full source SHA inventories. Verify only the selected source assets. No new forward/inference or predictions; Final Test SEALED. Stop after audit and wait for researcher selection.
Decision: 05_decisions/2026-11-30_RAFT_CURVE_AUDIT_SCOPE_REFINEMENT_V1.0.1.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-CURVE-AUDIT-SCOPE-REFINEMENT-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT预测曲线候选审计接续

Current main input baseline: f146b9bb52d94adb1236b3398688cf544be7365a
Current task: RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Read package: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/START_HERE.md
Codex prompt: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CODEX_EXECUTION_PROMPT.md

Execute the read-only existing-output audit in this order: WP15-B (all E0–E4 are non-retrieval; use only as no-retrieval curves), WP10 (verify actual final retrieval predictions and whether a valid no-retrieval counterfactual exists; Local branch is not automatically one), then WP15-A (B0 no-retrieval vs B1/B2 retrieval arms; verify local pointwise output arrays before drawing). WP17-CPA is non-retrieval optional background. WP14-FIT V1.1 formal fitting is not authorized.

Deliver CURVE_CANDIDATE_AUDIT.md, CURVE_CANDIDATE_TABLE.csv, AUDIT_RECEIPT.json and up to 1–2 lightweight preview plots. Preserve all registered Seed/date results and negative cases. Researcher selects candidates before final HRET six/seven-figure package is revised and executed.

No Fit, training, model forward/inference, backward, optimizer update, new prediction, retrieval recomputation, Top-K search/reorder, Scaler fit or Final Test access. Final Test SEALED.
Decision: 05_decisions/2026-11-30_RAFT_CURVE_CANDIDATE_AUDIT_V1.0.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-CURVE-CANDIDATE-AUDIT-WORKPACKAGE-ARCHIVE-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · GitHub连接恢复与HRET预测曲线审计接续

Repository: havvvv-li/RAFT-Chifeng-H96-Forecasting (Private), main.
Input main HEAD: 906dbd2dd2b52db70de8c16a59ea0c04f9598ed7
GitHub personal connection: read/write verified; push permission confirmed.
Current HRET visual package V1.1.0 remains archived but execution is on hold pending a read-only forecast-candidate audit.

Before final figure generation, inspect existing archived forecast outputs and experiment protocols across WP10, WP14, WP15-A, WP15-B and WP17-CPA. Determine whether genuine with-retrieval/without-retrieval predictions exist. Require same target, date, H96 origin/time axis, split, actual values, units/scaler and preferably same Seed; verify that retrieval is the controlled difference. Do not label WP15-B/WP17-CPA as retrieval, WP10 Value candidates as model forecasts, or WP14-FIT V1.1 engineering/dry-run as formal predictions. WP15-A must be verified directly. Cross-experiment/non-paired examples must be clearly labeled and cannot support a causal retrieval claim.

If a valid pair exists, use a publication-style time-series plot with Actual + No Retrieval + Retrieval, optionally a zoom inset and residual panel. A selected PV showcase is acceptable if the full registered Seed/date evidence and negative cases remain in the audit/manifest. Decide 6 vs 7 figures only after audit. No Fit/training/forward/retrieval recomputation/Top-K reorder/Final Test access. Final Test SEALED.

Decision: 05_decisions/2026-11-30_HRET_PREDICTION_CURVE_AUDIT_BEFORE_FINAL_FIGURES.md
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/GITHUB_CONNECTIVITY_AND_HRET_CURVE_AUDIT_DECISION_20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET V1.1.0 接续入口

Current task: RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130
Repository: havvvv-li/RAFT-Chifeng-H96-Forecasting (Private), main.
Input main HEAD: 5ec6cc47c7880a621825100780bca908fb17c76f
Work package: 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/START_HERE.md
Codex prompt: 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/CODEX_EXECUTION_PROMPT.md

V1.0.1 F01–F04已完成并保留。当前V1.1.0重新设计四图并新增F05/F06。开始时重新读取实际main HEAD、AGENTS、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、PROJECT_BINDINGS、科研绘图政策和V1.1.0工作包。

关键边界：WP14-FIT V1.1正式拟合未授权；F05仅为WP10历史候选未来Value轨迹，不是模型预测；F06为同日D4-PV/Wind支持结构对照。HRET没有Seed维度，不得补造。不得使用WP15-B/WP17-CPA非检索预测充当检索增强结果。无新Fit、训练、模型forward、检索重算、LFS下载或Final Test访问。Final Test SEALED。
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET V1.0.1 best-evidence showcase

Input main HEAD: d91d0e8265f462bf70c96ff77cffb4f5e2aa35d1
Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130
Status: V1.0.1_WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / CODEX_EXECUTION_NOT_YET_REPORTED / FIGURES_PENDING.

The active immediate task is the four HRET historical retrieval showcase figures. V1.0 remains unchanged as a historical package; V1.0.1 is the current execution package:
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130/

The researcher prefers best-evidence showcase figures: prioritize strong real PV cases, clear mechanism response, low-overlap historical candidates, and the best registered Seed/date where such a Seed exists. Current WP10/WP14 retrieval diagnostics have no Seed dimension; do not invent one. All selected cases must retain exact identity and be labelled illustrative/showcase. Complete dates, targets, controls, negative results and missing rows remain in the report/manifest.

Four figures:
- F01 WP10 Uni-PV Query/Top-K; full [key_start,value_end) rank-first non-overlap selection, expected ranks 1/4/5/9/18; raw curves only if local asset is present and verified.
- F02 WP14 D4-PV daylight vs D0/NC1/NC2; highlight 11-28, retain all three daily RMSE results.
- F03 WP14 D4-PV support diversity; all three Cold-Val dates, 11-28 highlighted.
- F04 WP10 Multi Key–Value transfer quality; PV highlighted, Wind/Load muted as target contrasts.

WP15-A B2-PV is separate evidence, not D4 mechanism. Do not merge it into the four main figures. Recent WP15-B/WP17-CPA forecasts did not use similarity retrieval and must not be represented as retrieval predictions.

The package includes START_HERE.md, FIGURE_SPEC_V1.0.1.md, DATA_SOURCE_BINDINGS.csv, FIGURE_SELECTION_AND_ACCEPTANCE_CONTRACT_V1.0.1.md, CODEX_EXECUTION_PROMPT.md. The original V1.0 files and global SCIENTIFIC_FIGURE_POLICY_V1.0 are not modified.

Drawing scope: archived development-only CSV/JSON, deterministic analysis and plotting, local existence audit of already-present raw assets. No new Fit, training, forward, retrieval recomputation, Top-K search, Final Test access or LFS auto-download. WP17-R1 is independent and is not a prerequisite. Final Test remains SEALED.

Codex has not executed this package in this turn; actual figures remain FIGURES_PENDING. Journal: 04_journal/2026/11/2026-11-30/ChatGPT/HRET-V1.0.1-BEST-EVIDENCE-SHOWCASE-REVISION-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · Continue HRET figure-selection review

Project: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96.
Repository: havvvv-li/RAFT-Chifeng-H96-Forecasting, Private, main.
Input main HEAD: 5cc4c07c65b7f4e656fd1b278af12987014a574a
Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130
Current status: V1.0 archived / V1.0.1 revision proposed / user confirmation pending / Codex not instructed / figures pending.

Read 11_reviews/2026-11-30_RAFT_HISTORICAL_RETRIEVAL_FIGURE_SELECTION_REVIEW.md and 05_decisions/2026-11-30_HRET_FIGURE_SELECTION_REVISION_PROPOSAL.md before issuing any Codex task. Original V1.0 work package remains unchanged. Do not execute the original prompt as-is until the user confirms the revised figure selection and a versioned V1.0.1 package/prompt is committed.

The recommended figure focus is D4-PV daylight performance and support diversity, with WP15-A B1/B2-PV shown as a separate experiment, WP10 Multi Value consistency with PV highlighted, and WP10 Top-20 full-footprint non-overlap selection. Full Query/Top-K raw curves may be shown only if the local raw NPZ/LFS asset is already available and identity-verified; do not auto-download the large LFS object or fabricate curves.

No changes to WP10/WP14/WP15-A experimental protocols, source results, split, model, checkpoint or metric definitions. No new Fit, inference, retrieval recomputation or Test access. Final Test remains SEALED. WP17-R1 V1.0.1 authorization remains a separate task and must not be started or awaited by this figure task.
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · Continue historical retrieval figure task

Current project: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96 forecasting.
Research baseline main HEAD: 0c95087be7f7f5c1593bf525af29d7fc44f82f8b.
Current immediate task: RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130.
Status: WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / FIGURES_PENDING.

Read first: actual latest main HEAD, AGENTS.md, HANDOFF.md, RESEARCH_STATUS.md, PROJECT_BINDINGS.md, 00_governance/CURRENT_RUN_STATUS.md, and:
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/START_HERE.md
Then read FIGURE_SPEC_V1.0.md, DATA_SOURCE_BINDINGS.csv and CODEX_EXECUTION_PROMPT.md.

Produce HRET-F01–HRET-F04 using only already archived WP10/WP14 Layer A/WP15-A CSV results. Do not wait for WP17-R1. Do not run training, model inference or retrieval again. Final Test remains SEALED. Full Query/Top-K raw curves are a separate local NPZ/LFS asset audit; the WP14 LFS pointer is about 222.6 MB and its local availability is unknown.

The current ChatGPT session could not inspect the Codex local workspace because workspace_info returned an internal error. This is not evidence that Codex is unavailable or idle. Check the actual local workspace and preserve any in-progress task. Submit all scripts, tests, true figures, manifest, receipts, asset audit, report and updated handoff to main.

Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-HISTORICAL-RETRIEVAL-FIGURES-WORKPACKAGE-20261130.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT retrieval evidence resume

Project: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96.
Input HEAD for this review: 7ca929bbb35bc409ffb852d3abed55e8813da99d.
Historical retrieval evidence is already archived in WP10/WP11/WP14/WP15-A; recent WP15-B/WP17-CPA cold-process experiments do not use similarity retrieval.

Do not wait for WP17-R1 to visualize historical retrieval experiments. First use:
- WP10 RETRIEVAL_CASES.csv and RETRIEVAL_VALUE_TRACKING.csv;
- WP14 Layer A RETRIEVAL_VIEW_RESULTS.csv, RETRIEVAL_NEGATIVE_CONTROLS.csv, RETRIEVAL_SUPPORT_DIVERSITY.csv;
- WP15-A NEIGHBOR_SUPPORT_SUMMARY.csv, RETRIEVAL_NEIGHBOR_SUPPORT.csv, COLD_CANDIDATE_COVERAGE_AND_CONCENTRATION.csv, RETRIEVAL_MARGINAL_VALUE_REPORT.md, RETRIEVAL_VALUE_TRANSMISSION_REPORT.md.

Prioritize historical candidate time-footprint and non-overlapping representative Top-K subsets (Uni-PV 2022-11-28 supports 5 non-overlapping Key windows), retrieval-only vs NC1/NC2, cold-candidate support heatmap, and Value correlation/dispersion heatmap.

Full Query-Key/Value trajectory overlays require verifying raw arrays/NPZ/LFS assets; do not assume the large WP14 RETRIEVAL_TOPK_CASES LFS pointer has been downloaded locally. Its reported object size is about 222.6 MB.

WP17-R1 V1.0.1 P2 remains necessary only for current Split V3.1 Query retrieval evidence (including 2022-12-14 Load) and the new D7-WP17 sequence-state audit. It is read-only diagnostic work, not a formal Fit.
---
# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT research resume

Current project: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96 forecasting. PRDFA-CfN is a separate project and was mentioned by mistake in the prior turn; do not combine the projects.
Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`, private, main.
Input HEAD for 2026-11-30 retrieval-visualization discussion: d98a8926e2e93f1b1dc0ab11280e5caca500234c.

Current active package: WP17-R1 V1.0.1. It is already authorized P0–P3 but remote execution receipt/results were not present at the input HEAD. Check latest main and local Codex runtime status before resuming.

The retrieval task is a Train-only historical support audit, not RAFT training and not an integrated retrieval-fusion model. The existing frozen figure contract R1-F08–F12 covers candidate support timeline, Top-K Value consistency, retrieval-only evaluation, Load downward-response support, and RAFT re-entry evidence. Presentation layouts are archived at:
04_journal/2026/11/2026-11-30/ChatGPT/RAFT-RETRIEVAL-VISUALIZATION-REVIEW-20261130.md

Do not change frozen retrieval definitions, K values, candidate pools, rank fusion, leakage gate, Split V3.1, Checkpoints, or Final Test boundary. Use real P0–P3 outputs to generate actual figures; no fabricated Top-K cases or results.
---
# CURRENT ACTIVE OVERLAY · 2026-11-30 · New-window resume anchor

User's stated research topic: PRDFA-CfN extreme-low-temperature Wind/PV/Load H96 forecasting.
User-designated sole formal archive: havvvv-li/RAFT-Chifeng-H96-Forecasting, branch main.
Latest input HEAD for this restore: 9044e1b74c87c1b2dd5d0f75730388506cadef3c.

Read first: AGENTS.md, HANDOFF.md, RESEARCH_STATUS.md, PROJECT_BINDINGS.md, 00_governance/CURRENT_RUN_STATUS.md, the active WP17-R1 V1.0.1 package and the governing turn-archive/figure policies. Use actual current main HEAD, not this historical SHA, when resuming.

Current repository evidence: WP17-CPA V1.0 six Fits complete; E0 remains baseline; WP17-R1 V1.0.1 P0–P3 execution has researcher authorization but no remote execution receipt/results are committed. Codex local process status is unknown. Final Test remains SEALED.

Existing Codex execution prompt:
06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/CODEX_EXECUTION_PROMPT.md
It authorizes P0→P1→P2→P3 diagnostic execution, not new formal Fits, NN training, parameter updates, checkpoint selection, model combination or Test access. Do not ask again for this existing authorization.

Mapping caveat: repository records identify RAFT-Chifeng-H96 / WP17-CPA / WP17-R1. The user's PRDFA-CfN label and CPADS V2.2.1/V2.2.2 summaries have not been mapped to a verified path/Commit in this repository. Do not merge or relabel by assumption.

---

# CURRENT ACTIVE OVERLAY · 2026-11-29 22:43 HKT · WP17-R1 V1.0.1 P0–P3 execution authorized

Authorization baseline main HEAD: 543440581c946b8c945e2d02d5ccf96f649cec19
Authorization commit: 181710fde519c2a32d82a391c9d4123d3c9fc610
Active package: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md
Task ID: WP17-R1.0.1-P0-P3-FORMAL-DIAGNOSTIC-20261129
Decision: EXECUTION_AUTHORIZED / CODEX_READY_TO_RUN / NOT_STARTED / NO_NEW_FIT / FINAL_TEST_SEALED.

The researcher explicitly authorized Codex to execute P0–P3 in one pass under the frozen V1.0.1 protocol. Authorization is recorded in EXECUTION_AUTHORIZATION_V1.0.1.json. Scope: P0 asset/source/dependency binding; P1 D+S Seed42/3407 C/V inference reproduction, strict external Q/FiLM hooks, fixed-checkpoint Train-only historical-trajectory Ridge Probe, Attention lag, energy-response error decomposition and 2022-12-14 Load evidence; P2 Train-only D0–D6, D7-WP17, D7-WP14, TRAIN_AVAILABLE/HISTORY_DISJOINT, Top-K lock, leakage tests, post-lock Val Value evaluation and negative controls; P3 independent recalculation, scientific figures, report, RAFT re-entry decision and GitHub archive.

Hard limits: WP17 formal new Fit=0; neural network training=0; model parameter updates=0; backward=0; Optimizer updates=0; checkpoint reselection=0; model combination=0; Final Test payload reads=0. Final Test remains SEALED. The protocol's Ridge diagnostic readout fitting is explicitly authorized but is not a WP17 formal Fit and does not update ColdEncoder or any Checkpoint. Val future power may be read only by the independent Value evaluator after RETRIEVAL_QUERY_LOCK and all leakage tests pass.

Codex must execute in the real local Windows research workspace, not merely prepare scripts or return a waiting status. Do not ask the researcher for approval again. Execute P0→P1→P2→P3 in one task; block only the branch whose pre-registered gate fails, continue independent valid branches, and report PASS/BLOCKED/FAILED/NOT_RUN honestly. No P0–P3 computation has yet been performed in the authorization commit; Codex execution is pending.

Codex prompt: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/CODEX_EXECUTION_PROMPT.md
Authorization decision: 05_decisions/2026-11-29_WP17_R1_V1.0.1_EXECUTION_AUTHORIZATION.md
Journal: 04_journal/2026/11/2026-11-29/ChatGPT/WP17-R1-V1.0.1-EXECUTION-AUTHORIZATION-20261129.md

---

# CURRENT ACTIVE OVERLAY · 2026-11-29 · WP17-R1 V1.0.1 method revision and execution preparation

Input main HEAD: 95a0af924d7d25be8a86fb387c3e382dc657418e
Current package: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md
Decision: METHOD_REVISION_APPROVED / PACKAGE_ARCHIVED / READY_FOR_EXECUTION_AUTHORIZATION / CODEX_EXECUTION_NOT_AUTHORIZED.

V1.0.1 is a separate versioned package; WP17-R1 V1.0 remains a historical reference. The revision freezes three corrections: (1) fixed-Checkpoint Probe uses 32,304 unique Train timestamps and compares T*, S_t, Z_t, S_t+Z_t against 24 past-temperature trajectory descriptors, with five blocked folds and 384-slot embargo; it does not predict S_t from itself. (2) D7-WP17 is the primary 480×8 aligned state-sequence view with a fixed equal-channel standardized MSE score; D7-WP14 preserves the original 20-feature WP14 temperature summary as a separate historical comparator. They are never combined. (3) Codex receives one unified P0→P1→P2→P3 execution contract with source/hash checks, strict path hooks, retrieval lock, leakage tests, outputs and figures.

Verified research assets remain the same: PHYS_V31_DEVELOPMENT.npz, D+S two-Seed C/V Checkpoints and mechanism arrays, six WP17 Fit archives, E0 comparison predictions, WP17/WP15/WP14/WP12 source snapshots and 27 frozen dependency identities. No new Fit or source-data regeneration is required.

This turn authored and archived V1.0.1 only. EXECUTION_AUTHORIZATION_V1.0.1.json keeps Codex execution, P0 source binding, real Checkpoint forward, Probe, retrieval and Value evaluation as NOT_AUTHORIZED. No NPZ/PT loaded, no real model forward, no retrieval, no training, no backward, no optimizer update, no checkpoint selection, no Test payload read. Final Test remains SEALED.

Review: 11_reviews/2026-11-29_WP17_R1_V1.0.1_METHOD_AND_CONSISTENCY_REVIEW.md
Decision: 05_decisions/2026-11-29_WP17_R1_V1.0.1_METHOD_REVISION.md
Journal: 04_journal/2026/11/2026-11-29/ChatGPT/WP17-R1-V1.0.1-REVISION-AND-PREPARATION-20261129.md

---

# CURRENT ACTIVE OVERLAY · 2026-11-29 · WP17-R1 archive sufficiency review

Reviewed HEAD: 19c83cb5bf567c5dc5185ecbc6fdda275f83180e
Decision: ASSET_SUFFICIENT_WITH_PREFLIGHT_CONDITIONS.

Verified: PHYS_V31_DEVELOPMENT.npz (1,418,565 bytes; P0 receipt: 33,888 rows, Train 33,024 / Context 192 / Val 672); D+S Seed42/3407 C/V checkpoints, development prediction NPZs and full mechanism NPZs; all six WP17 Fit archives; E0 prediction NPZs for both seeds; WP17 source, archived WP15/WP14/WP12 dependencies and 27-entry frozen-source identity receipt. P0 previously verified Python 3.10.18, PyTorch 2.2.2+cu121, CUDA 12.1 and RTX3050 Laptop GPU. No new Fit or source-data regeneration is required.

ChatGPT can inspect source/CSV/JSON and review exported results, but cannot run the real fixed-checkpoint PyTorch forward hooks, 32,304-point Probe or 32,209-candidate retrieval in the same local Windows runtime. Codex is required for computation.

Pre-execution clarifications: (1) reverify the 27 frozen dependencies and absolute D:/codex code/... path; (2) Codex Probe instruction corrected to 32,304 unique target timestamps; (3) add instantaneous 8-channel S_t Ridge control alongside T* and Z, because Z receives the full state sequence; (4) distinguish legacy WP14 D7 (20-feature temperature summary) from WP17 D7 (480x8 state sequence), and freeze the latter's score before execution.

No real forward or retrieval run in this review. No Fit, backward, optimizer update, checkpoint selection or Test access. Final Test SEALED. Execution authorization remains NOT_AUTHORIZED.
Review: 11_reviews/2026-11-29_WP17_R1_ARCHIVE_SUFFICIENCY_REVIEW.md

---

# CURRENT ACTIVE OVERLAY · 2026-11-29 · WP17-R1 diagnostic work package

Input main HEAD 47a06a9406cf90b249e9e1166b3ded3a063b53bc. Researcher approved the complete WP17-R1 design and archive: low-temperature state representation, conditional-path dependency, energy-response mismatch, and Train-only historical retrieval support audit for RAFT re-entry.

Unique entry: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/START_HERE.md
Protocol: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.md
Codex prompt: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/CODEX_EXECUTION_PROMPT.md

WP17 V1.0 six Fits and E0 remain frozen; no model promoted. R1 will use existing D+S C/V checkpoints and archived predictions/mechanism arrays, strict post-projection Q/FiLM hooks, fixed C Probe, true token-lag diagnostics, daily bias/centered-error decomposition, and Train-only D0–D7 retrieval support audit. The existing zero-Z path is not a strict path-off because the biased Linear layers remain active; R1 corrects this without modifying frozen V1.0 source.

Status: DESIGN_APPROVED / WORKPACKAGE_ARCHIVED / CODEX_EXECUTION_NOT_AUTHORIZED. This turn only authored and archived the package. No real checkpoint forward, no retrieval computation, no real data diagnostic execution, no backward, no Optimizer updates, no new Fit, no checkpoint selection, no model combination. Final Test 2022-12-20–12-31 remains SEALED. EXECUTION_AUTHORIZATION_V1.0.json explicitly leaves all Codex execution and real diagnostic operations NOT_AUTHORIZED; researcher must separately authorize execution.

Decision: 05_decisions/2026-11-29_WP17_R1_DIAGNOSTIC_WORKPACKAGE_APPROVAL.md
Journal: 04_journal/2026/11/2026-11-29/ChatGPT/WP17-R1-WORKPACKAGE-DESIGN-20261129.md

---

# 新窗口万能接续指令
已绑定 RAFT 赤峰 2022 风光荷 H96 日前预测、https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting ，无需替换项目名或URL。不得保留母版专属实验事实；不得以本指令代替正式实验批准。

## A. ChatGPT
继续我的 RAFT 赤峰 2022 风光荷 H96 日前预测 研究。唯一正式科研档案为GitHub私人仓库 https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting ，main。先使用获准GitHub连接读取最新HEAD、AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md及 00_governance 下的 TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md。按HANDOFF读取当前有效协议、历史专题、决策、最新科研日志、Codex回执及真实实验结果；恢复研究背景、思路、演变、事实、结论、未解决问题、授权与下一步。你负责科研分析、方案、判断、协议、任务书和审阅；Codex负责授权工程和实验。每轮回复无论只有文字或产出文件，均凝练记录、提交所有新增科研文件、更新HANDOFF和必要状态；写前核对最新HEAD、合并他方事实、不强推；提交后实际核验并返回Commit和路径。给Codex任务先上传完整工作包、明确输入Commit、范围、权限及验收。每次准备有绘图脚本和合成验收，完成有真实科研图、图件索引及来源。禁止擅改冻结协议、未经批准真实拟合或测试解封、未授权外传。缺连接权限或旧窗口未提交内容，明确报告，不虚构。接续本轮也必须归档；若无具体任务，仅恢复事实、建议下一步，不自动开展未经授权实验。

## B. Codex
继续 RAFT 赤峰 2022 风光荷 H96 日前预测 工程。唯一正式科研档案为GitHub私人仓库 https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting ，main。先同步实际最新HEAD，保留未提交工作及正在运行的冻结目录，读取AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md及00_governance内逐轮接续和科研绘图规范，再按指定任务Commit读取正式协议、工作包、配置、证据和回执。仅执行已授权工程、脚本、测试及正式运行支持；不替代研究者批准实验、不修改冻结数据/模型/协议、不解封测试。每轮工作和回复都提交新增文字、源码、配置、脚本、日志、测试、结果、图件、失败及恢复证据；更新工程日志及HANDOFF工程事实。实验准备有独立绘图脚本与合成测试，运行完成有实际真实/预测或真实/生成图、FIGURE_MANIFEST；缺图用合法既有结果补绘，不重训。写前同步HEAD合并事实、不强推，真实提交后复核。每轮回复Task ID、输入/输出Commit、branch、实际仓库路径、未提交项及原因、运行权限与测试状态。没有新任务时只恢复状态并提交日志，不自动训练。缺权限或证据如实报告，不虚构。

## 应急
旧窗口上下文突然超限也可直接发送A/B；仅已提交事实可自动恢复，未提交部分需核对补录。连接器权限不能通过文本自动授予。

历史入口：13_reports/research-history/V1.0/README.md；授权及实况以最新HEAD与实际回执为准，不使用过期运行状态。


## 当前归档标准补充（2026-11-27）
新窗口读取`00_governance/UNIVERSAL_RESEARCH_STANDARD_V2.1_ADOPTION.md`、`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.1.md`及V1.2工作包。V1.1已SUPERSEDED。Codex按科研问题、关键证据、独立复算和核心成果清晰度验收，不按文件数量验收。Final Test SEALED。


## 2026-11-29 当前运行提示
最新WP17 P0/P1已通过、Git预检修复及新Release已签发；先读HANDOFF最上方当前事实及 04_journal/2026/11/2026-11-29/ChatGPT/RAFT-CONTEXT-RESTORE-WP17-CURRENT-STATUS-20261129.md；正式运行仅研究者手动，Final Test SEALED。

## 2026-11-30 · HRET历史检索精选四图V1.0.1完成

Task RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130；输入cdf7170c6e5ff04139afa1efaceaed48bc46d64a；main。状态FIGURES_COMPLETE：F01原Top20完整足迹贪心选择1/4/5/9/18；F02 D4-PV daylight109点五指标与三日RMSE（11-28正例，11-29/30反例完整）；F03三日D4-PV多样性，F04 WP10 Multi九条目标日期记录。每图PNG300dpi+SVG，合成验收与四图视觉检查PASS，8个绑定源SHA全匹配。报告13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md；图件12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/；Manifest/回执/原始资产审计位于同后缀10_experiments目录。可复算输入子表和完整负面结果表均归档。

WP10本机Value数组存在，但完整Query/Key轨迹及物理映射未认证；WP14已存在222565746字节LFS表为候选元数据，无逐点轨迹。按批准合同F01时间足迹、F02指标回退，不伪造曲线、不自动下载LFS。图件是历史retrieval-only/Oracle条件精选，不是端到端H96收益或稳定泛化结论。D4-Wind高重叠、D4-Load缺行、WP15-A B2独立辅助与正式B0总体选择差异保留报告。Fit/training/forward/backward/optimizer update/retrieval recomputation/Test access均0；Final Test SEALED。WP17-R1独立，未启动或干扰；原OWNER.json保留未跟踪不动。输出Commit以实际Git回执为准。
