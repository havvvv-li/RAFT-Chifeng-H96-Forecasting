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

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT曲线候选审计轻量执行范围 V1.0.1

Input main HEAD: c9357cd4e084b170986c696f284f34f31d37d4a4
Task ID: RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Status: READY_FOR_CODEX / EXECUTION_PENDING.
Current execution prompt: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CODEX_EXECUTION_PROMPT.md
Scope refinement: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/EXECUTION_SCOPE_REFINEMENT_V1.0.1.md

Researcher requested that Codex focus only on the core deliverable and avoid unnecessary work. The active execution order is now WP15-A → WP10 → WP15-B as needed; WP17 is skipped by default. The core goal is to find 1–2 genuine, identity-clear no-retrieval/retrieval prediction-curve comparisons with actual values.

Do not exhaustively scan all dates/Seeds/models; do not build generic audit frameworks or synthetic tests; do not create a full SHA inventory. Verify only the selected candidate source assets and necessary identities. Keep existing scientific rules: WP15-B E0–E4 are non-retrieval; WP10 branch outputs are not automatically final/no-retrieval predictions; cross-experiment stitching is not a strict paired comparison; local-day improvement must not be described as overall retrieval gain.

Deliver a concise report, compact candidate table, up to two preview plots, and short receipt. No Fit/training/forward/inference/new prediction/retrieval recomputation/Top-K reorder/Final Test access. Final Test SEALED. Stop after candidate audit and wait for researcher selection; do not create final HRET six/seven figures.
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-CURVE-AUDIT-SCOPE-REFINEMENT-20261130.md
Decision: 05_decisions/2026-11-30_RAFT_CURVE_AUDIT_SCOPE_REFINEMENT_V1.0.1.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT预测曲线候选审计 V1.0

Input main HEAD: f146b9bb52d94adb1236b3398688cf544be7365a
Task ID: RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
Status: WORKPACKAGE_ARCHIVED / DESIGN_FROZEN / READY_FOR_CODEX / EXECUTION_PENDING.
Package: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/START_HERE.md
Codex prompt: 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CODEX_EXECUTION_PROMPT.md

The previously archived HRET audit-first decision is now expanded into a complete read-only Codex work package. Researcher priority is WP15-B first, WP10 second; WP15-A is added as a targeted supplementary source because its archived reports identify B0 as no-retrieval and B1/B2 as retrieval-enabled arms with same-Seed C/Cold-Val paired summaries.

Critical verified correction: WP15-B V1.2 E0–E4 are all non-retrieval arms (no retrieval call, no Key-Value bank/cache). They are valid no-retrieval prediction sources only, not retrieval-on/off pairs. WP10 has archived multi-scale retrieval and local-branch output contracts; local branch is not automatically a no-retrieval counterfactual. WP15-A pointwise prediction-array availability must be checked in the local workspace; metrics alone cannot produce a curve. WP14-FIT V1.1 formal fitting remains unauthorized; WP17-CPA is non-retrieval.

Audit deliverables: CURVE_CANDIDATE_AUDIT.md, CURVE_CANDIDATE_TABLE.csv, AUDIT_RECEIPT.json and up to 1–2 lightweight candidate previews. Cold-Val/PV preferred; retain all registered Seeds/dates and contrary results. No final figure generation until researcher selects cases.

No Fit/training/forward/inference/new prediction/retrieval recomputation/Top-K search or reorder/Scaler fit/Final Test access. Final Test SEALED. Codex has not executed this package in this ChatGPT turn.
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-CURVE-CANDIDATE-AUDIT-WORKPACKAGE-ARCHIVE-20261130.md
Decision: 05_decisions/2026-11-30_RAFT_CURVE_CANDIDATE_AUDIT_V1.0.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · GitHub连接恢复 / HRET预测曲线候选审计先行

Input main HEAD: 906dbd2dd2b52db70de8c16a59ea0c04f9598ed7
Task ID: GITHUB-CONNECTIVITY-AND-HRET-CURVE-AUDIT-20261130
GitHub connector: READ_WRITE_VERIFIED; repository permissions include admin/maintain/pull/push.
Current repository: havvvv-li/RAFT-Chifeng-H96-Forecasting (Private), main.
Current HRET package: 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/ (archived, not executed).

Researcher raised that endpoint-to-endpoint prediction curves may exist in other archived experiments; do not infer none merely because current HRET data bindings are retrieval-only. Revised next-step recommendation: conduct a read-only audit across WP10/WP14/WP15-A/WP15-B/WP17-CPA for genuine paired with-retrieval/without-retrieval forecast outputs before freezing final 6/7 figures.

Pairing priority: same target/date/origin/H96 timeline/split/Seed/true values/units/scaler, with retrieval as the controlled difference. WP15-B/WP17-CPA are known not to use similarity retrieval; do not mislabel them. WP10 retrieval Value traces are not model forecasts. WP14-FIT V1.1 formal fitting remains unauthorized. WP15-A must be verified from its own frozen protocol and outputs. Cross-experiment/non-paired cases may only be shown as separately identified illustrative cases, not as a causal retrieval ablation.

For progress presentation, a clear PV Cold-Val positive case may be highlighted, but complete registered Seed/date evidence and contrary results must remain traceable in the manifest/report. Preferred academic figure: Actual + no-retrieval forecast + retrieval forecast on identical axes, optionally zoom inset and residual panel; Chinese labels and caption below.

Status: CURVE_CANDIDATE_AUDIT_RECOMMENDED / AWAITING_RESEARCHER_CONFIRMATION / CODEX_NOT_INSTRUCTED. HRET V1.1.0 six-figure design remains a candidate and is not the final frozen package until this audit is resolved. No Fit/training/forward/retrieval recomputation/Top-K reorder/Test access this turn. Final Test SEALED.

Journal: 04_journal/2026/11/2026-11-30/ChatGPT/GITHUB_CONNECTIVITY_AND_HRET_CURVE_AUDIT_DECISION_20261130.md
Decision: 05_decisions/2026-11-30_HRET_PREDICTION_CURVE_AUDIT_BEFORE_FINAL_FIGURES.md
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET V1.1.0 六图视觉重设计

Input main HEAD: 5ec6cc47c7880a621825100780bca908fb17c76f
Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130
Status: WORKPACKAGE_ARCHIVED / DESIGN_FROZEN / READY_FOR_CODEX / EXECUTION_PENDING.
Active package: 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.1.0-20261130/

HRET V1.0.1 F01–F04 已完成并归档，原图与报告保持不变。当前新任务为V1.1.0：对F01–F04进行中文化和图型重设计，并新增F05候选未来Value轨迹、F06同日PV/Wind支持结构对照。

六图设计：
- F01：Top-20完整时间足迹双层时间轴＋局部放大；
- F02：D0/D4/NC1/NC2指标哑铃/点线图＋三日逐日RMSE；
- F03：D4-PV三日支持结构热力图；
- F04：WP10 Multi weighted Value相关性/离散度热力图＋Key相似度—未来Value相关性散点；
- F05：WP10 Uni-PV Top-20历史未来Value轨迹（20×96×1候选数组），不是端到端模型预测；
- F06：同日D4-PV/D4-Wind候选支持结构对照，LFS仅用本机已有缓存。

关键边界：WP14-FIT V1.1仍为9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED；不得绘制或声称当前已有检索增强模型端到端预测曲线。WP10本机Value候选数组存在，但Query/Key原始轨迹未认证。真实目标PV曲线仅在目标、时间轴、通道及归一化映射通过时叠加。HRET检索数据无Seed维度。不得混入WP15-B/WP17-CPA非检索预测。

仅绘图与开发域已归档资产审计；Fit/training/forward/retrieval recomputation/Top-K search/Test access均为0；不下载LFS；Final Test SEALED。

V1.1.0工作包、图件规范、数据源绑定、验收合同、Codex指令和ChatGPT日志已归档。Codex尚未执行，六张真实图仍PENDING。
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

# CURRENT ACTIVE OVERLAY · 2026-11-30 · HRET figure-selection review

Input main HEAD: 5cc4c07c65b7f4e656fd1b278af12987014a574a
Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130
Status: CONTEXT_RESTORED / HISTORICAL_EVIDENCE_RECHECKED / FIGURE_REVISION_RECOMMENDED / USER_CONFIRMATION_PENDING / CODEX_NOT_INSTRUCTED / FIGURES_PENDING.

The active task remains the four historical retrieval figures HRET-F01–F04 from WP10/WP14 Layer A/WP15-A. The original V1.0 package is archived and remains unchanged; this turn did not send Codex an execution instruction or generate figures.

Research judgment: a positive, mechanism-supported PV case may be prioritized for the main figures, provided it is labeled illustrative rather than overall performance. Keep complete target/date evidence and negative findings in the review report. D4 and WP15-A B1/B2 are separate experiment definitions.

Key rechecked facts:
- WP14 D4 = target-specific Power + future Oracle Weather retrieval view.
- D4-PV Cold-Val daylight aggregate: D0/D4 RMSE 219.6475/179.4824; MAE 191.0743/155.0101; intraday corr 0.8911/0.9307; diff corr 0.7265/0.7470; Ramp MAE 23.4821/19.3681. Random/mismatch are worse.
- D4-PV support diversity across 11-28/29/30: 8/6/7 reference dates; mean footprint overlap 0.316/0.352/0.368; effective neighbors approximately 20.
- D4-Wind aggregate RMSE improves but intraday/diff correlation is weak and candidate overlap is about 99.1%; do not force it into the positive main display. Load has no D4 row.
- WP15-A B2-PV support is strong but is a distinct arm and does not establish end-to-end promotion; WP15-A overall formal B0 remains best.
- WP10 Multi shows shared Key scores but target-dependent Value future correlation; PV is the clearest positive case.
- WP14 PV daily RMSE is mixed across the three Cold-Val dates; retain all three days in daily displays.
- Greedy non-overlap using the full candidate footprint [key_start, value_end) still selects WP10 ranks 1/4/5/9/18.

Recommended V1.0.1 figure revision: F01 full-footprint non-overlap Top-K timeline with optional raw curves only if local NPZ/LFS identity is verified; F02 D4-PV daylight vs D0/NC1/NC2; F03 WP14 D4-PV support diversity plus a separately labeled WP15-A B1/B2-PV panel; F04 WP10 Multi Value consistency plus WP14 PV daily daylight diagnostics.

The global SCIENTIFIC_FIGURE_POLICY_V1.0 and WP10/WP14/WP15-A experimental protocols are not changed. Review: 11_reviews/2026-11-30_RAFT_HISTORICAL_RETRIEVAL_FIGURE_SELECTION_REVIEW.md. Proposal: 05_decisions/2026-11-30_HRET_FIGURE_SELECTION_REVISION_PROPOSAL.md. Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130.md.

No new Fit/training/backward/optimizer update/model forward/retrieval recomputation occurred. Final Test access=0; SEALED. WP17-R1 V1.0.1 P0–P3 authorization remains independent and unchanged; this figure task neither waits for nor starts it.
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT historical retrieval figure task

Input research baseline main HEAD: 0c95087be7f7f5c1593bf525af29d7fc44f82f8b
Task ID: RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130
Status: WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / FIGURES_PENDING.

The active immediate task is the four historical retrieval figures from WP10/WP14 Layer A/WP15-A. Do not wait for WP17-R1; these existing outputs are sufficient for the four summary figures. Recent WP15-B/WP17-CPA experiments did not use similarity retrieval and must not be described as RAFT retrieval-enhanced predictions.

Verified:
- WP10 RETRIEVAL_CASES.csv: 17,040 records; Uni-PV 2022-11-28 period=1 Top-20 yields 5 greedy non-overlapping Key windows (ranks 1,4,5,9,18).
- WP14: NC1=Random, NC2=Key-Value mismatch. D4 retrieval-only value improves Wind/PV vs D0; no D4-Load archived row. No stable end-to-end retrieval gain is established.
- WP15-A: B1 cold support weight is zero for all targets; B2-PV support improves strongly; B2-Wind/Load limitations remain. B2 changes both scoring and weight geometry.
- WP10 Multi Value tracking and WP14 daily K20 metrics support the Value consistency/dispersion figure.
- Full Query/Top-K raw curves still require local NPZ/LFS asset audit; do not assume the ~222.6 MB WP14 LFS object is locally present.

Work package:
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/START_HERE.md
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/FIGURE_SPEC_V1.0.md
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/DATA_SOURCE_BINDINGS.csv
06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/CODEX_EXECUTION_PROMPT.md

Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-HISTORICAL-RETRIEVAL-FIGURES-WORKPACKAGE-20261130.md
No new Fit, model forward, retrieval recomputation or Test access in this turn. Codex local process status remains UNKNOWN; the workspace inspection tool returned an internal error. WP17-R1 V1.0.1's existing authorization is separate and unchanged.
---

# CURRENT ACTIVE OVERLAY · 2026-11-30 · Historical RAFT retrieval evidence review

Current project: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96. PRDFA-CfN is a separate research line.

Input HEAD for this turn: 7ca929bbb35bc409ffb852d3abed55e8813da99d
Task ID: RAFT-RETRIEVAL-HISTORICAL-EVIDENCE-AND-FIGURE-AVAILABILITY-20261130
Journal: 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-RETRIEVAL-HISTORICAL-EVIDENCE-AND-FIGURE-AVAILABILITY-20261130.md

GitHub connector correction: the current session does have the authorized personal GitHub connector; the previous claim that it was unavailable was an assistant invocation error, not a repository permission failure.

Important research correction: historical RAFT retrieval evidence already exists in WP10/WP11/WP14/WP15-A. Recent WP15-B and WP17-CPA model experiments do not use similarity retrieval. WP17-R1 V1.0.1 is a read-only current-Split V3.1 retrieval-support audit, not a formal Fit and not a prerequisite for visualizing historical retrieval results.

Verified historical assets include:
- WP10 RETRIEVAL_CASES.csv (17,040 records with Query date, mode, rank, Key/Value time windows, npz_key) and RETRIEVAL_VALUE_TRACKING.csv.
- WP14 Layer A receipt: 24,433 Train candidates, 68 Ordinary days, 3 Cold days/one event, 118,164 Top-K rows, 19,441 metric rows, 13,089 support rows; zero formal fits/backward/optimizer/Test access.
- WP14 Layer A retrieval-only D4 vs D0 and NC1/NC2 results; D4 improves Wind/PV retrieval-only metrics, while Load remains D0.
- WP14 support diversity exposes severe overlapping-window concentration, particularly D4 Wind; D4 PV has more distinct dates and lower overlap.
- WP15-A support audit: B1 Cold-Val has zero cold event weight for all targets; B2 PV has stronger cold candidate support, but Wind/Load remain weak.
- WP14 formal B0/B1/B2 fit selection: Cold nMSE means B0 no retrieval 0.20989, B1 0.21456, B2 0.22357; no stable end-to-end retrieval gain.
- Old WP14 D7 continuous cold-state view had no Cold confirmation and did not beat D6 on Ordinary Val for Wind/PV.

Figure availability:
- Historical candidate time distribution and non-overlapping display subsets can be produced now; Uni-PV 2022-11-28 has 5 greedy non-overlapping Key windows within Top-20.
- Retrieval-only vs negative controls and support/value summary heatmaps can be produced now.
- Full Query/Top-K raw trajectory overlays require checking archived raw data/NPZ/LFS payload. WP14 RETRIEVAL_TOPK_CASES is LFS-backed (object size ~222.6 MB); only its pointer was verified by the connector in this turn.
- Old D7 evidence supports D6-vs-D7 summary comparison, not an eight-channel D7-WP17 contribution heatmap.
- Current 2022-12-14 Load prediction curve can use WP17 predictions without R1; current 12-14 retrieval support and D7-WP17 require WP17-R1 P2.

Next: create a retrospective figure set from WP10/WP14/WP15-A now; Codex should inspect LFS/raw trajectory assets for full Query-Key/Value plots. Continue WP17-R1 under existing authorization for current Split V3.1 queries; do not wait for R1 to make historical figures.
---
# CURRENT ACTIVE OVERLAY · 2026-11-30 · RAFT retrieval visualization review

Current project identity: RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96 forecasting. The user explicitly corrected the prior turn: PRDFA-CfN is a separate research line; its mention was a slip. Do not map PRDFA-CfN or CPADS work packages into this RAFT repository.

Input HEAD for this turn: d98a8926e2e93f1b1dc0ab11280e5caca500234c
Task ID: RAFT-RETRIEVAL-VISUALIZATION-REVIEW-20261130
Active package remains WP17-R1 V1.0.1 under 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/.
P0–P3 remains researcher-authorized; remote execution status at this input HEAD remains NOT_STARTED/no Codex result receipt. Local Codex process status is unknown.

Research question reviewed this turn: how to visualize the similarity retrieval mechanism for a research progress presentation. The current P2 is a Train-only historical retrieval-support audit, NOT a trained RAFT model and NOT an end-to-end retrieval-fusion predictor. Do not describe retrieval as already integrated into the forecast model.

The existing figure contract already includes R1-F08 candidate support timeline, R1-F09 Top-K Value consistency, R1-F10 retrieval-only value, R1-F11 Load downward-response support, and R1-F12 RAFT re-entry evidence. Presentation-oriented layouts and interpretation boundaries are archived in 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-RETRIEVAL-VISUALIZATION-REVIEW-20261130.md.

Next: Codex executes already-authorized WP17-R1 P0–P3; then use real retrieval outputs to render R1-F08–F12 and prepare a 4–5 figure progress-report selection. No new Fit, no model updates, no Final Test access.
---
# CURRENT ACTIVE OVERLAY · 2026-11-30 · New-window context restore

Input main HEAD: 9044e1b74c87c1b2dd5d0f75730388506cadef3c
Task ID: PRDFA-CFN-CONTEXT-RESTORE-20261130
Repository: havvvv-li/RAFT-Chifeng-H96-Forecasting (Private) / branch main
Decision: CONTEXT_RESTORED / WP17-R1-V1.0.1_EXECUTION_AUTHORIZED_BUT_REMOTE_NOT_STARTED / NO_NEW_FIT / FINAL_TEST_SEALED.

This window re-read AGENTS.md, HANDOFF.md, RESEARCH_STATUS.md, RESEARCH_RESUME_PROMPT.md, PROJECT_BINDINGS.md, CURRENT_RUN_STATUS.md, the turn-archive and figure policies, and the full active WP17-R1 V1.0.1 package. Latest verified main HEAD before this turn's archive was 9044e1b74c87c1b2dd5d0f75730388506cadef3c; no later Codex result receipt was present in the remote history.

Current active package: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md
Existing execution prompt: 06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/CODEX_EXECUTION_PROMPT.md
Existing authorization: 05_decisions/2026-11-29_WP17_R1_V1.0.1_EXECUTION_AUTHORIZATION.md and package EXECUTION_AUTHORIZATION_V1.0.1.json.

WP17-CPA V1.0 six Fits are complete; E0 remains the formal baseline; no arm was promoted. WP17-R1 V1.0.1 is a read-only diagnostic/retrieval-support audit package. It has explicit P0–P3 authorization, but the remote record still says NOT_STARTED and no P0–P3 receipt/results are committed. Codex local process state is unknown and must be checked at execution time.

Hard limits: no new formal Fit, no neural-network training, no backward/Optimizer/model parameter updates, no checkpoint reselection, no model combination, no Final Test payload access. Final Test 2022-12-20–12-31 remains SEALED. Val future power can only be read by the independent Value evaluator after Top-K lock and leakage tests pass.

Next action: Codex executes the already-authorized prompt P0→P1→P2→P3 in the real Windows workspace; do not create a duplicate package or ask again for the existing authorization. Journal: 04_journal/2026/11/2026-11-30/ChatGPT/PRDFA-CFN-CONTEXT-RESTORE-20261130.md.

Scope note: the user refers to the research as PRDFA-CfN, while current repository records identify RAFT-Chifeng-H96 / WP17-CPA / WP17-R1. CPADS V2.2.1/V2.2.2 was not found in current active records or recent commit messages; do not import it as a formal fact until its mapping/path/Commit is established.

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

# CURRENT ACTIVE OVERLAY · 2026-11-29 · WP17正式结果独立科研审阅

本轮Input 68e291aff3161f416f347b79a960403268e016b8；WP17六Fit已全部完成并由Codex归档，120 epoch、120840 updates。ChatGPT读取8个原始NPZ、归档指标/日志/机制摘要/两张实际PNG，重新计算日内动态与逐日水平-中心误差。状态 SIX_FITS_COMPLETE / NO_ARM_PROMOTED / POSTFIT_DIAGNOSTICS_RECOMMENDED / NO_NEW_FIT_AUTHORIZED。E0 .108872874；D .113188946；D+S .140908489；W .112565104（C Cold raw 双Seed mean nMSE），只有W3407通过全部12保护且改善；D光伏有增益、负荷退化；DS退化集中12月14日，负荷主要日均水平偏差；W改变损失贡献但收益不稳定。保留E0基准，不自动组合或开启新Fit。E0分层及旧敏感性已由Codex复算；固定C Probe/严格路径关闭/Train支持性诊断尚待研究者明确授权；不重训。RAFT保留后续低温知识检索研究。Final Test SEALED。本轮仅读取已归档结果、数值复算和文档归档，无真实模型计算或Test载荷读取。实际本机进程未核验；旧0/6及RUNNING快照仅为历史。

详见 11_reviews/2026-11-29_CHATGPT_WP17_V1.0_FORMAL_QUANTITATIVE_REVIEW.md；04_journal/2026/11/2026-11-29/ChatGPT/WP17-V1.0-FORMAL-QUANTITATIVE-REVIEW-20261129.md；11_reviews/WP17_20261129/COLDVAL_DYNAMIC_RECOMPUTED.csv；11_reviews/WP17_20261129/COLDVAL_DAILY_TARGET_NMSE.csv。下方保留历史。

---

# 2026-11-29 当前接续事实（覆盖以下历史状态快照）

本轮输入 main `696d2f007442346d0c8e5d9b697bf84f642ccb00`，任务 RAFT-CONTEXT-RESTORE-20261129。已恢复历史H01–H08、WP15-B正式选择和诊断、WP16机制缺口、WP17 V1.0冻结协议、P0/P1及Windows Git preflight修复证据。当前唯一入口：06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/START_HERE.md；协议以 PROTOCOL_FREEZE_P0_20261128.json 的 FROZEN 标记为准，候选文件名不代表未冻结。

- P0 A–G PASS，P1 ENGINEERING_READY；此前同步BLOCKED已解决。原失败记录保留。
- WP17 D/D+S/W各Seed42/3407，共6个新Fit；E0复用，不重训。最新归档状态 ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO，0/6；本轮不能核验实时本机进程。第一次启动失败早于Fit，为Git子进程WinError2，已针对性修复且七项合成Git测试PASS。
- 当前有效Release SHA256 `b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a`；旧f73040e2…启动值失效。当前命令见 13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129/RUN_COMMANDS.md。先由研究者status；若0/6且无锁/异常，使用新formal；若有合法中断则resume，不删除原结果。Codex不得代启动。
- WP15-B V1.2正式基线 E0 / NO_ENHANCEMENT 不变；WP16科学定义缺口保留，暂不推进旧矩阵。RAFT保留后续faithful/cold-aware检索方向，未完成全部R1/R2。
- 保留正式6 Fit所有V/C/LAST、预测、机制数组、指标和图件。固定C Probe、E0严重度配对、严格路径干预摘要及严重度饱和解释仍待正式运行后获准补证，不重训、不改当前release。未实测提速，不改变预算。Final Test SEALED。
- 本轮仅档案恢复及文档归档，不新增执行授权、不运行真实模型、不访问Test、不修改冻结协议、源代码、配置或release。

完整日志：04_journal/2026/11/2026-11-29/ChatGPT/RAFT-CONTEXT-RESTORE-WP17-CURRENT-STATUS-20261129.md

---

# CURRENT ACTIVE OVERLAY · 2026-11-28 · WP17-CPA V1.0

## 2026-11-28 · WP17-CPA V1.0 P0接续阻断（仓库同步故障，非科研审计失败）

Codex新窗口本机接续报告（文件暂存于其本机，未推送）：初始本机工作区位于`D:/codex code/RAFT-Chifeng-H96-Forecasting`，分支main，Input Commit `c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c`，初始工作树干净；本机origin/main仍指向c34c64e。Codex通过`git ls-remote`观察到远端main为`92ee022f053d8fe6489ed62ddc5abc70c25adc5a`，但fetch未成功，因此远端Git对象未下载，WP17 V1.0工作包在本机缺失。

已记录的传输失败：默认fetch先出现`Could not resolve host: github.com`；后续fetch出现`curl 52 / Empty reply from server`；强制HTTP/1.1重试仍失败。一次ls-remote成功仅获得远端引用，不代表fetch完成。Codex运行环境中的GitHub连接器调用返回`Unknown tool github.fetch_file`，未取得远端正文；该错误不能证明仓库权限被拒绝。Win32_Process CIM检查失败，Get-Process限定查询未发现匹配进程，但不足以证明所有Runner均不存在；未停止或修改任何进程。

本轮ChatGPT另通过已连接的GitHub账户实时核验：main仍为`92ee022f053d8fe6489ed62ddc5abc70c25adc5a`，并成功读取WP17 V1.0的START_HERE、CODEX_EXECUTION_PROMPT及P0任务书。故远端工作包存在且当前连接器可读；故障定位在Codex本机Git传输/其连接器调用链，而非工作包缺失或科研设计失败。

审计状态：P0-A因最新仓库/工作包未同步而BLOCKED；P0-B–G均NOT_EXECUTED（不是审计失败）；协议未冻结；P1 NOT_STARTED。不得根据聊天概述代替正式P0任务书，不得自行补造数据统计或PASS。

本机失败检查点报告称Output Commit `b64d88b`（完整SHA须由Codex本机核实）尚未推送，且基于旧Input Commit c34c64e。它不是远端事实，不得直接强推或覆盖main；恢复同步后须先备份本机分支/提交，fetch最新main，比较提交图与差异，再以非破坏方式合并/移植失败日志和必要状态更新。不得reset、force-push或覆盖冻结目录。

授权未变：P0只读审计已授权；仅P0 A–G全部PASS后自动继续P1工程准备。正式六Fit仍由研究者手动启动，Codex不得启动；WP17正式Fit 0/6，未执行真实Train/Val模型forward/backward/Optimizer更新/预测/Checkpoint选择；Final Test 2022-12-20至12-31持续SEALED，未访问载荷。

下一步：先恢复Codex本机GitHub HTTPS/DNS/代理/网络传输并成功fetch最新main；若连接器继续报Unknown tool，应使用Codex环境中实际可用的GitHub动作或本机Git传输，不再调用不存在的动作名。同步完成后读取完整WP17 V1.0工作包，保留本机失败检查点，重新执行P0 A–G；P0 PASS后按既有授权进入P1。


**当前主线：** 多尺度极端低温过程表征＋连续严重度感知学习＋低温过程条件化的多尺度动态协同预测；RAFT保留为后续低温知识检索增强方向。

**当前唯一WP17入口：** [WP17-CPA V1.0 START_HERE](06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/START_HERE.md)。研究者已批准第一阶段D、D+S、W各Seed42/3407共6个新增Fit；E0复用WP15-B V1.2两个正式Seed。V0.2系列及V0.3均为历史版本，不再作为Codex执行依据。

**当前授权：** P0只读审计和P1工程准备已授权；正式Fit由研究者本人手动启动，Codex不得启动。P0/P1不得真实模型forward/backward/Optimizer.step/预测/Checkpoint选择，不得访问Final Test载荷。P1通过后才交付唯一人工PowerShell启动命令。Final Test 2022-12-20至12-31持续SEALED。

**底层数据/训练合同仍继承：** V3.1、WP15-B V1.2及双Seed补充（L720/H96、15分钟、32209 Train窗、Oracle-weather、Batch32、20 Epoch、V/C选模和12项1.05保护）。E0已完成且不得重训。最新main HEAD以GitHub实时分支为准；本覆盖层后接历史HANDOFF，不删除旧事实。

---

# RAFT 赤峰 H96 科研总 HANDOFF
## 先读
[AGENTS](AGENTS.md)、[项目绑定](PROJECT_BINDINGS.md)、[状态](RESEARCH_STATUS.md)、[接续](RESEARCH_RESUME_PROMPT.md)、[历史H01–H08](13_reports/research-history/V1.0/README.md)、[决策台账](05_decisions/2026-11-25_RAFT_DECISION_REGISTER.md)、[审阅](11_reviews/2026-11-25_CHATGPT_WP_GITHUB_INIT_REMOTE_REVIEW.md)。本轮输入 b15eea4003fcef9dca3794ec17a62f4be691077d；输出以Git记录为准。工程事实见 [CURRENT_RUN_STATUS](00_governance/CURRENT_RUN_STATUS.md)，原清单和证据索引保留。
## 科研主线
低温稀缺工况可信知识迁移。ICML2025 RAFT高保真复现：R1-A48项，四模式L720选优；WP9发现每日监督L720仅80步、逐epoch Train Loss缺失；WP10/11恢复stride1首12项，改善仍不足。WP12/14天气条件检索；WP14九项正式Fit，Cold C nMSE B0 .20989、B1 .21456、B2 .22357，B0胜。WP15-A只读诊断：基础动态不足、候选未选中/重复、相位、物理输出、Value失配、跨目标干扰；B2 PV内部依赖不等于总体净增益。先基础动态增强，再检索重设计，再显式低温过程；不自动组合或新增拟合。历史结果按各自域、种子和口径解释。
## 当前有效协议
[共同V3.1](03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/SOURCE_SPLIT_V3_1/FINAL_DATA_SPLIT_PROTOCOL_V3_1.md)；[V1.2](03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/01_WP15_B_PROTOCOL_V1.2.md)+[双Seed补充](13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/V1.2_DUAL_SEED_ADDENDUM.md)，[10项注册表](13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/FIT_REGISTRY.csv)。Train1/1–12/10；Context12/11–12；Val12/13–19，Cold13–17，Aux18–19；Test12/20–31，Cold20–22，30–31未知。L720/H96，15min，32209 stride1窗、96相位；固定日前336仅子集。E0从头，E1水平动态，E2 Ramp，E3振幅，E4软相位；42/3407、10Fit、200epoch、201400计划更新；2026/123未注册。V/C raw nMSE，候选C相对同Seed E0-C七天12指标1.05保护，Cold五日双Seed均值主选，允许E0胜出；PV投影另报。Oracle天气离线。V1.1停用，旧域不当新公平对照。
## 运行及权限
Codex 11-25核验时R1-A48、WP11首12、WP14九项完成；WP15-A完成；WP15-B V1.2实际0项启动、无活跃Runner。上轮科研GO审阅不等于启动；此次治理不新增授权，不自动启动，不改变冻结工程。Final Test SEALED。历史受限数据、混合真值及图件按权限本机保留。
## 下一步
H01–H08及原日志已合并；[证据交叉表](00_governance/CHATGPT_REMOTE_EVIDENCE_CROSSWALK.csv)46/51匹配，5待精确补证。原ZIP成员索引待原件补；G08/G10/G15待闭环。先按 [同步及独立绘图准备](06_workpackages/governance/WP_GITHUB_INIT_SYNC_V1.0/START_HERE.md) 执行并提交回执，保持冻结Runner不变；然后研究者按既定WP15-B和真实运行状态继续，WP15-C/D/第三Seed/最终测试另行决策。每轮核HEAD、提交全部科研文件与日志、更新HANDOFF、回读、不强推。


## 暂存元数据补交（同轮后继提交）
原暂存ZIP的两个待补文件已原字节恢复：`00_governance/CHATGPT_ARCHIVE_MEMBER_INDEX.csv`（1366成员，221253字节，SHA256 `2b1ff745463d362ac62d7c2485096b66fd99b88dcd9ee10dd34e23acf9024f9c`）及 `99_archive/chatgpt-init-20261125/ORIGINAL_SHA256_MANIFEST.txt`（2910字节，SHA256 `82a8db5fa0060362f7cf80ba28429aca3e12625e0733bf9dfcaaf907571ad0b1`）。两份Git blob与本机原字节计算完全一致。原清单只认证暂存原件，不认证更新后的远端正文。此前待补两文件的记录保留为过程证据，现已关闭；G08仍有5项原始证据精确映射待确认，G10图件与G15双端同步待完成。同步任务读取同目录 `METADATA_CLOSURE.md`，无需研究者另传暂存ZIP或重复补传这两个文件。未新增实验授权；Final Test SEALED。

## WP-GITHUB-INIT-SYNC V1.0 · 2026-11-26

输入 183d3f0b7f8e68127c22406737ca573637073c2a。两条 ChatGPT 提交与 39 条变更已同步。五项原件精确补证，51/51 源映射通过。[交叉表](00_governance/SYNC_EVIDENCE_CROSSWALK.csv) · [18 项验收](00_governance/WP_GITHUB_INIT_SYNC_ACCEPTANCE.md)。

WP15-B 独立后处理可从现有结果重绘，[接口及合成验收](12_figures/wp15b_v12/README.md)。真实图仍待正式结果，WP9 原绘图脚本仍缺。实况核验 0/10、无活跃 Runner、无输出目录。[实况](00_governance/SYNC_RUN_STATUS.json)。现行 V1.2 机制、划分和双 Seed 未改变；本轮只做接续与绘图准备。Final Test SEALED。后续须以研究者安排及实时回执为准，继续逐轮 GitHub 归档。


## 2026-11-26 · WP15-B V1.2 正式运行授权
研究者已明确批准E0–E4 × 42/3407共10Fit并亲自手动启动。AUTHORIZED / MANUAL LAUNCH PENDING CONFIRMATION；上次核验0/10，本轮尚无实际启动证据。授权 05_decisions/2026-11-26_WP15B_V12_FORMAL_RUN_AUTHORIZATION.md；监控验收 06_workpackages/wp15b_v12/WP15B_FORMAL_RUN_MONITOR_AND_ACCEPTANCE.md；日志 04_journal/2026/11/2026-11-26/ChatGPT/WP15B-V12-FORMAL-AUTHORIZATION.md。冻结release SHA256 77eac1601e0c949439e587ea68aa24a3d700dc7dbbb2fa2c3ca30c68daf77282。旧准备未授权回执是历史事实，不改写；不新增签发、代码/配置/数据/选择改动。G08/G15已闭环，G10真实图及历史缺项不阻断。Final Test SEALED，其他Fit与测试未授权。


## 2026-11-26 · WP15-B V1.2 正式结果归档任务
研究者报告10项正式Fit已运行完成，要求Codex上传并提交GitHub。此为用户报告，尚未核验本机回执；当前状态应为 RESULTS_REPORTED / AUDIT_PENDING，不预先宣称10/10 PASS或已完成归档。已建立完整Codex任务包 06_workpackages/wp15b_v12/WP15B_V12_RESULTS_ARCHIVE_20261126/START_HERE.md，验收矩阵及数据权限规则同目录。输入工作包前HEAD 23795a01f33e14681dcba61d33798515a98b9a76；任务包Commit 13a05561be088542bfb77ec3c71fb4a7406883df。要求只读核验10Fit、200Epoch、7输出SHA、V/C选模与双Seed保护、Cold-Val主排序；合法时运行冻结独立绘图器，不训练/不推理。真值预测NPZ、权重、混合图件本机留存，提交合法汇总、日志、回执、图件Manifest/Receipt及SHA。Final Test SEALED，Test读取/预测/指标均禁止。本轮不改冻结工程与实验协议。


## 2026-11-26 · WP15B-V12-RESULTS-ARCHIVE-20261126

WP15-B V1.2 / V3.1 现为 FIT_COMPLETE / FIGURES_COMPLETE_WITH_DECLARED_GAPS。10/10、200 Epoch、201,400 已提交更新，70 个正式输出均核验。独立复算选 **E0 / NO_ENHANCEMENT**。真实 196 份 PDF 本机保留，180/180 预测项完整；E1 两条分支轨迹无保存。旧 V/C 定义、Seed 和冻结参数未改。无后续实验授权；Final Test SEALED。

- [事实报告](13_reports/WP15-B_V1.2_FORMAL_RESULTS_20261126.md)
- [正式结果与合法日志](10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL)
- [真实图件索引](12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md)


## 2026-11-26 · ChatGPT逐轮归档纠偏与图件访问权限纠正

研究者指出前一轮ChatGPT回复未按强制制度完成逐轮科研记录及GitHub提交。重新读取 `AGENTS.md`、`TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md` 与 `RESEARCH_COLLABORATION_PROTOCOL_V1.0.md`：每轮回复（含简短讨论/确认）均须写 `04_journal`、更新HANDOFF及必要状态、核对HEAD并提交回读。本轮补记前一轮遗漏；不声称前一轮已归档。

**撤回前一轮真实图件上传建议。** `RESTRICTED_ASSET_ACCESS_REGISTER.csv` 将真实图件标记 `transfer_permission=none`；`12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md` 明确真实PDF含真实观测/逐点预测，标记 `REAL_RESTRICTED_LOCAL` 并保留本机。不得上传PDF、PNG转换件、截图、NPZ、Checkpoint或其他权限为none的资产。只提交被许可的非敏感汇总、索引、哈希和审计元数据；后续审阅须先确认合规访问路径。

WP15-B事实基线不变：V1.2/V3.1 10/10 Fit、200 Epoch、201,400已提交更新，正式选择E0 / NO_ENHANCEMENT；真实196份PDF（1753页）本机保留，180/180预测图验收，两项E1分支轨迹缺项已登记。无新增训练/推理/Test访问，Final Test SEALED。详见 [逐轮日志](04_journal/2026/11/2026-11-26/ChatGPT/WP15B-REVIEW-ARCHIVE-CORRECTION.md)。后续继续严格执行逐轮归档闭环。


## 2026-11-26 · WP15-B V1.2阶段判断与曲线诊断下一步

WP15-B V1.2 **没有加入相似检索**：E0为B0无检索基线，E1–E4分别是Level-Dynamic、Ramp loss、amplitude loss、soft phase weighting；全臂均无Key-Value库/retrieval调用。检索与显式低温过程建模按协议留待基础预测研究后。

正式结果仍为 E0 / NO_ENHANCEMENT。E4两Seed通过12项七日Val保护但Cold均值略差于E0（+0.052%）；E3略差（+0.538%）；E2 Cold均值虽低5.17%，但Seed42改善、Seed3407恶化且两Seed分别违反保护门槛2项/4项；E1均值差5.22%，保护失败7项/5项。不能只看E2均值宣布增益。

E0 C槽Cold-Val raw聚合指标初步显示：Wind/Load Ramp相关弱（约0.28–0.31、0.145），Load幅值比约0.87–0.95且逐日不稳，PV白天幅值比约0.86–0.87但Ramp相关较好（约0.80），Wind峰值时刻误差约13–15个15min步。以上是聚合指标诊断，不等于已完成真实曲线视觉审阅；最终根因仍待分析。本轮无Persistence对照，不能判定E0绝对优劣；Cold-Val为连续五日而非五个独立事件。

**下一步建议为本机只读曲线诊断，不是重训。** 图件Manifest中准确的10张首轮目标是E0–E4 × Seed42/3407，每Fit一张 `C__Cold-Val__all__raw` PDF，全部留在本机。依据 `DATA_ACCESS_AND_ARCHIVE_POLICY.md` 与访问清单 `transfer_permission=none`，不得上传GitHub或当前对话，也不得转PNG/截图规避。Codex可在本机查看并制作本地接触表；对外只提交无逐点序列/图像/NPZ/Checkpoint的聚合文本诊断报告。此工作包目前为建议，尚未执行/授权。详见 [逐轮日志](04_journal/2026/11/2026-11-26/ChatGPT/WP15B-V12-CURVE-DIAGNOSTIC-PLAN.md)。Final Test SEALED。


## 2026-11-26 · WP15-B研究方向讨论与逐轮归档纠偏

研究者再次提醒每轮科研讨论均须实际写入04_journal、更新HANDOFF/必要状态并提交GitHub。本轮已依据最新HEAD及AGENTS、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL、RESEARCH_COLLABORATION_PROTOCOL完成补记。此前未提交的讨论不追认为当时已归档。

**PDF权限纠正：** 上一轮ChatGPT肯定建议上传真实PDF的答复不符合当前访问登记，现撤回。真实图件在RESTRICTED_ASSET_ACCESS_REGISTER.csv中为transfer_permission=none，图件README标记REAL_RESTRICTED_LOCAL。本轮未上传PDF/PNG/截图/NPZ/Checkpoint，也未修改权限。研究者关于放宽外传权限的意见登记为待明确提案；如需变更，须先明确资产类别和目的地并更新访问登记。

**研究判断（候选假设，不是结论）：**
1. V3.1 Train低温阳性日12天，样本支持有限；相似检索可能提高历史低温知识可访问性，但不能创造缺失工况，必须评价近邻多样性、可信度和预测净增益。
2. WP15-B V1.2没有显式低温过程状态编码；可研究快速降温冲击C、持续极冷/累积暴露R及多尺度状态演化。
3. H96一次性96点预测可能存在局部动态跟踪不足、Ramp幅值收缩、峰谷相位偏移；现有Wind/Load Ramp聚合指标提供线索，但最终根因须经逐日曲线诊断。
4. 风光荷可能存在共享表示负迁移；部分共享、目标专属分支、共享—专属专家和条件路由均为候选，先做逐目标误差与梯度冲突诊断，不预先选定复杂MoE。

**事实边界：** WP15-B V1.2是无检索基础预测实验，E0为B0无检索基线，E1–E4为Level-Dynamic/Ramp/amplitude/soft phase机制。10/10 Fit完成、200 Epoch、201,400次已提交更新、正式选择E0 / NO_ENHANCEMENT。它没有验证检索机制是否有效。真实196份PDF、1753页本机保留，180/180预测图已验收，两项E1分支轨迹未保存。Cold-Val五天为连续留出窗口，不等于五个独立事件；无Persistence对照，不能判断E0绝对优劣。

**下一步建议：** 先对E0–E4 × Seed42/3407的10份C槽、Cold-Val、raw、all图进行开发域曲线诊断。访问登记未变更前，PDF仅本机查看，对外只提交获准的非敏感聚合文字。曲线诊断完成后再决定低温过程编码、检索重设计、多目标协同和动态解码的实验次序。此处WP16–WP19均未冻结；无新Fit、推理或Test授权，Final Test继续SEALED。

详见 [本轮逐轮科研记录](04_journal/2026/11/2026-11-26/ChatGPT/WP15B-RESEARCH-DIRECTION-AND-ARCHIVE-CORRECTION.md)。

## 2026-11-26 · 新 ChatGPT 窗口接续交接

研究者因上下文接近上限准备新建ChatGPT窗口。本轮已新增完整接续说明：
[01_background/CHATGPT_NEW_WINDOW_HANDOFF_20261126.md](01_background/CHATGPT_NEW_WINDOW_HANDOFF_20261126.md)。

交接锚点 main HEAD：6d12d3aa941f8bd1a07df5d98761d0d8cebf80ac（新窗口启动仍须重新核验最新HEAD）。新窗口必须先读README、AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、RESEARCH_RESUME_PROMPT、CHANGELOG、逐轮协作/绘图/目录规范、CURRENT_RUN_STATUS、决策台账；再读历史H01–H08、V3.1、WP15-B V1.2、双Seed补充、注册表、正式结果、验收/选模/保护/访问清单、真实图件索引和最新ChatGPT日志。

当前事实基线：WP15-B V1.2 / V3.1 10/10 Fit完成，200 Epoch，201,400次已提交更新，70/70正式输出SHA核验，正式选择E0 / NO_ENHANCEMENT；180/180预测诊断PDF通过验收，196份真实PDF/1753页本机保留，两项E1分支轨迹缺项已登记。WP15-B不含检索；E0为无检索B0，E1–E4为Level-Dynamic/Ramp/amplitude/soft phase机制对照。Final Test SEALED。

下一步建议为WP15B-V12-CURVE-DIAGNOSTIC-LOCAL-ONLY：10份C槽/Cold-Val/raw/all真实PDF本机只读诊断；目前仅为建议，未授权Codex执行。当前访问登记transfer_permission=none，禁止上传PDF/PNG/截图/NPZ/Checkpoint。新窗口不得自动Fit、推理、读取Test或改变协议。

交接文件明确继承每轮科研日志、HANDOFF/状态/CHANGELOG更新、HEAD核对、真实Git提交与远端回读制度；ChatGPT负责科研分析/方案/审阅，Codex负责获准工程实施，研究者批准实验与权限。另提示PROJECT_BINDINGS和部分旧状态文件可能保留0/10初始化快照，须按日期和证据核验并提出同步，不静默覆盖历史。

详见逐轮日志：04_journal/2026/11/2026-11-26/ChatGPT/NEW-CHAT-CONTINUATION-HANDOFF-20261126.md。

## 2026-11-26 · ChatGPT新窗口启动指令比较与统一

研究者比较简明启动指令与长篇项目交接指令。本轮依据 AGENTS、RESEARCH_RESUME_PROMPT、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL、RESEARCH_COLLABORATION_PROTOCOL、SCIENTIFIC_FIGURE_POLICY 及当前仓库状态核验后，确定：研究者的简明指令更适合作为新窗口主启动指令；长篇交接文件作为研究背景与阶段事实补充。新增统一主指令 [CHATGPT_NEW_WINDOW_START_PROMPT_V1.1_20261126.md](01_background/CHATGPT_NEW_WINDOW_START_PROMPT_V1.1_20261126.md)，详细背景仍见 [CHATGPT_NEW_WINDOW_HANDOFF_20261126.md](01_background/CHATGPT_NEW_WINDOW_HANDOFF_20261126.md)。

主指令补入 PROJECT_BINDINGS、CURRENT_RUN_STATUS、协作协议、目录规范、决策台账、历史专题和专项交接的读取要求，并要求按日期/Commit/正式结果/机器回执核对旧状态快照。当前 PROJECT_BINDINGS 仍保留早期20 Epoch/0-of-10信息，CURRENT_RUN_STATUS顶部保留早期0/10快照，而后续结果记录及 RESEARCH_STATUS/HANDOFF 已记录 WP15-B V1.2 10/10、200 Epoch、E0正式选择；须保留历史，不静默覆盖。

本轮只核验仓库制度并整合启动指令；未修改实验协议、结果、数据划分、权限或授权。无新增Fit/推理/Test访问授权，Final Test SEALED。逐轮日志见 [START-PROMPT-COMPARISON-AND-UNIFICATION-20261126.md](04_journal/2026/11/2026-11-26/ChatGPT/START-PROMPT-COMPARISON-AND-UNIFICATION-20261126.md)。

## 2026-11-26 · ChatGPT新窗口科研上下文恢复

本轮输入 main HEAD：`07045eee0cae03da102f80b798559af054aa09a1`。已重新核验实际HEAD及指定六份核心文件，并按其指向读取 PROJECT_BINDINGS、CURRENT_RUN_STATUS、协作/目录制度、H01–H08、决策台账、WP15-B V1.2/V3.1/双Seed协议、Codex结果归档回执、正式指标、图件索引和最新ChatGPT日志。详细逐轮记录见 [科研上下文恢复日志](04_journal/2026/11/2026-11-26/ChatGPT/RESEARCH-CONTEXT-RESTORE-AND-CURRENT-STATE-20261126.md)。

当前事实：WP15-B V1.2 / SPLIT V3.1 的 E0–E4 × Seed42/3407 共10/10 Fit PASS，200 Epoch、201,400次已提交更新、70/70输出SHA核验；正式选择 **E0 / NO_ENHANCEMENT**。独立后处理生成196份真实PDF/1753页，其中180/180预测图验收通过；E1两条独立分支轨迹未保存，保持缺项。真实PDF、NPZ、Checkpoint等仍按 `transfer_permission=none` 留在本机。无新增Fit、推理或Test访问，Final Test SEALED。

本轮科研判断：WP15-B V1.2是无检索基础预测实验，不能据E0胜出判定RAFT检索失败。现有聚合指标提示Wind/Load Ramp响应弱、PV白天幅值偏小，但真实曲线根因尚未视觉诊断；无Persistence对照，Cold-Val五日是连续留出窗口而非五个独立事件。

下一步建议为研究者批准后本机只读审阅10份 E0–E4 × 双Seed、C槽、Cold-Val、raw真实图；不训练、不新增预测、不重选Checkpoint、不读取Final Test。曲线诊断工作包仍未获执行授权。WP15-C/D、检索重设计、显式C/R低温过程编码、共享—专属多任务和第三Seed均未授权。本轮未启动实验。

PROJECT_BINDINGS / CURRENT_RUN_STATUS中的早期0/10记录保留为历史时点，不再作为当前状态；本轮通过日期化覆盖层与状态表更新纠正。旧窗口未提交的聊天/本机材料无法自动恢复，如有须由研究者补充。本轮没有修改冻结科研协议或权限。


## 2026-11-26 · 真实PDF外传决策与本机曲线诊断工作包

研究者询问是否把10份真实Cold-Val PDF上传GitHub并由当前ChatGPT审阅。本轮重新核验访问登记、WP15-B数据访问政策、真实图件README和科研绘图政策：真实PDF `transfer_permission=none`，包含真实观测/逐点预测；禁止上传GitHub或当前对话，也不得转PNG/截图、LFS、Release、Actions Artifact等规避。GitHub连接器也不支持二进制PDF视觉读取。故**不批准直接上传10份真实PDF**，不修改访问权限。

支持替代方案：Codex在研究者本机只读审阅10份PDF，原件和所有真实曲线派生图留本机；只提交经脱敏审计的聚合文字报告/审计回执。当前ChatGPT审阅报告和已有合法聚合指标，不声称直接看过PDF。完整任务书：
[`06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/START_HERE.md`](`06_workpackages/wp15b_v12/WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0/START_HERE.md`)。

本轮工作包状态 `PREPARED_NOT_AUTHORIZED`：研究者尚未明确批准本机只读诊断，Codex不得开始实际PDF读取/渲染/分析。无训练、推理、Test访问授权，Final Test SEALED。详见 [逐轮科研日志](04_journal/2026/11/2026-11-26/ChatGPT/WP15B-V12-PDF-TRANSFER-DECISION-AND-LOCAL-ONLY-WORKPACKAGE-20261126.md)。


## 2026-11-26 · 真实PDF GitHub—ChatGPT流转权限修订提案

研究者提出真实科研曲线可提供给私人GitHub和当前ChatGPT，认为旧 `transfer_permission=none` 过于严格，阻碍科研协作。已验证当前ChatGPT可通过GitHub连接读取PNG的base64并将图像直接传入视觉上下文；PDF二进制本身不能由该接口直接渲染。因此推荐Codex上传选定PDF原件并逐页渲染PNG，ChatGPT再从GitHub读取PNG，无需研究者手工压缩上传。

建议最小范围：10份 E0–E4 × Seed42/3407、C/Cold-Val/raw/all PDF（每份9页）及90张对应PNG。NPZ、Checkpoint、原始气象/功率、其他图件和Final Test不自动开放。当前仅为权限修订提案，待研究者确认具体范围；本轮未改访问登记、未上传文件、未启动Codex诊断。详细日志：[`04_journal/2026/11/2026-11-26/ChatGPT/WP15B-PDF-GITHUB-CHATGPT-TRANSFER-REVISION-PROPOSAL-20261126.md`](`04_journal/2026/11/2026-11-26/ChatGPT/WP15B-PDF-GITHUB-CHATGPT-TRANSFER-REVISION-PROPOSAL-20261126.md`)。Final Test SEALED。


## 2026-11-26 · WP15-B真实曲线图件有限共享授权（10 PDF + 30 PNG）

研究者已明确批准10份指定真实PDF进入私人GitHub并供当前ChatGPT视觉审阅。按绘图器9页结构，本轮只导出第1页逐日H96、第2页连续五日趋势、第4页日内Ramp，共30张PNG；不制作全部90张。10份PDF合计2,290,563 bytes（约2.18 MiB）。其余60页保留在PDF原件中；其他186份PDF、其他图件、NPZ、Checkpoint、原始数据和Final Test不在授权范围。

授权决策：[05_decisions/2026-11-26_WP15B_REAL_FIGURE_TRANSFER_AUTHORIZATION_AND_POLICY_V1.1.md](05_decisions/2026-11-26_WP15B_REAL_FIGURE_TRANSFER_AUTHORIZATION_AND_POLICY_V1.1.md)。Codex任务包：[CODEX_TASK.md](06_workpackages/wp15b_v12/WP15B_V12_REAL_FIGURE_TRANSFER_V1.0/CODEX_TASK.md)，源PDF与页面清单同目录。访问登记仅更新10条PDF权限；30条PNG待Codex生成后登记SHA。

状态：AUTHORIZED_READY_FOR_CODEX / TRANSFER_NOT_YET_EXECUTED。Codex仅执行既有文件核验、复制、3页/PDF渲染、提交和回读；无训练、推理、指标重算、NPZ/Checkpoint/原始数据读取。Final Test继续SEALED。逐轮日志：`04_journal/2026/11/2026-11-26/ChatGPT/WP15B-REAL-FIGURE-TRANSFER-AUTHORIZATION-AND-30-PAGE-SCOPE-20261126.md`。

## WP15-B V1.2 · Cold-Val 曲线有限共享

十份 C 槽 Cold-Val 原始 PDF 和三十张指定页面归档至 [真实图件目录](12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/README.md)，逐文件回读证据见 [Transfer Receipt](12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/ASSET_TRANSFER_RECEIPT.json)。此轮仅传递既有图件。正式实验结果和训练授权沿用既有记录，Final Test 保持 SEALED。


## 2026-11-27 · WP15-B V1.2 C槽Cold-Val真实曲线视觉审阅

输入HEAD：`d2ea2f7fa2602d4eca7c371b73ed00c2c779e063`。已通过私人GitHub读取并逐张审阅10份PDF对应的30张180 dpi PNG（E0–E4 × Seed42/3407，C/Cold-Val/raw/all，2022-12-13至17；P1逐日H96、P2连续五日拼接、P4 signed within-day Ramp）。远端资产核验回执为10 PDF + 30 PNG，40/40 SHA通过，30/30 PNG可解码。

**首轮视觉结论：** 风光荷日级/低频轮廓可部分捕捉，但局部快速变化、高幅值Ramp、阶跃和转折明显被平滑。负荷动态失配最突出；风电存在局部峰谷/相位偏差及Seed敏感性；光伏日周期较好，但高出力日峰值收缩和过渡Ramp偏差仍在。E2的Wind Ramp MAE双Seed降低约6.92%/15.91%，但极端Ramp仍未恢复，且Val保护失败2/4项；E3 Load幅值误差小幅改善但整体未胜E0；E1负荷机制指标双Seed恶化；E4整体近似E0。正式选择仍为 **E0 / NO_ENHANCEMENT**，不重选。

P2是五个独立H96日预测的拼接图，不是H480单次预测。Cold-Val是连续五日窗口，不是五个独立事件；无Persistence对照，不能据此评价E0相对持续性基线的绝对优劣。完整报告：[首轮视觉审阅](`11_reviews/2026-11-27_CHATGPT_WP15B_COLDVAL_CURVE_VISUAL_REVIEW.md`)；逐轮日志：[本轮记录](`04_journal/2026/11/2026-11-27/ChatGPT/WP15B-COLDVAL-CURVE-VISUAL-REVIEW-20261127.md`)。

下一步仅建议先整理目标×日期×Seed×误差类型诊断矩阵，优先负荷动态，其次风电快速变化和Seed敏感性，再看光伏峰值偏差。精确逐点/高Ramp尾部量化需另行批准已有Cold-Val数组只读访问。无新Fit、预测、推理、指标重算或Test访问；Final Test继续SEALED。


## 2026-11-27 · 新窗口科研上下文恢复与当前阶段判断

输入 main HEAD：`5f0c6e4271067ffb0fda1dc2857514a5c56e2f31`。本轮重新核验六份核心治理/接续文件，并读取 PROJECT_BINDINGS、CHANGELOG、CURRENT_RUN_STATUS、决策台账、H01–H08历史、WP15-B V1.2/V3.1/双Seed协议、正式结果、最新视觉审阅报告及日志。

**当前阶段覆盖：** WP15-B V1.2 / V3.1 已完成10/10 Fit、200 Epoch、201,400次已提交更新、70/70输出SHA核验，正式选择E0 / NO_ENHANCEMENT。指定10 PDF + 30 PNG的40项共享资产SHA核验通过，30张PNG已完成视觉审阅。现阶段是开发域误差结构诊断，不是新Fit阶段。WP15-B为无检索基础预测实验，不能据E0胜出判断RAFT检索失败。

**当前视觉诊断事实：** 风光荷日级轮廓可部分捕捉，但局部动态、高幅值Ramp、阶跃和转折明显被平滑；Load最突出，Wind其次且存在Seed敏感性，PV日周期相对较好但峰值/过渡仍有偏差。E1–E4没有稳定跨目标、跨Seed净增益，正式选择不变。Cold-Val为连续五日窗口而非五个独立事件；本轮图件无Persistence对照，不能判断E0绝对优于持续性基线。

**下一步建议（非授权）：** 先对既有Cold-Val逐点预测/真值资产做只读定量诊断，构建目标×日期×Seed×Lead矩阵，重点量化Load动态、Wind高Ramp和Seed差异、PV峰值/相位。当前授权仅覆盖指定PDF/PNG，不含NPZ、Checkpoint或原始数据；须研究者另行明确批准逐点数组只读访问后，才可建立Codex工作包。无新Fit、预测、推理或指标重算授权。WP16及检索重设计、C/R过程编码、多目标协同、第三Seed和Final Test均未获授权。

本轮未实时查询研究者本机Runner/PowerShell，仓库中最后的机器状态记录不应冒充当前实时进程状态。可检索的旧窗口最新视觉审阅与仓库记录一致，未发现有证据支持的后续未提交决定；旧窗口本机未提交文件/未发送草稿无法自动读取，若存在须由研究者补充。详见 [本轮科研恢复日志](04_journal/2026/11/2026-11-27/ChatGPT/RESEARCH-CONTEXT-RESTORE-AND-CURRENT-STATE-20261127.md)。Final Test继续SEALED。


## 2026-11-27 · WP15-B Cold-Val只读定量诊断已获批准并发布工作包

研究者明确批准对既有WP15-B V1.2的Cold-Val预测/真值数组开展只读定量诊断，并允许将脱敏聚合统计、指标图、报告、审计回执及合法代码提交私人GitHub供当前ChatGPT审阅。

工作包：[START_HERE](06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.0/START_HERE.md)；[Codex完整任务书](06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.0/CODEX_TASK.md)；[10项NPZ身份/SHA清单](06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.0/INPUT_ASSET_MANIFEST.csv)；[授权决策](05_decisions/2026-11-27_WP15B_COLDVAL_QUANT_DIAGNOSTIC_AUTHORIZATION_V1.0.md)。工作包输入HEAD为`8ff38c1ed067f64c0b5265eeb7abf37840ed0076`，发布Commit为`8fcc75635ad868fdaf59f19dd81af1e9b0e73da8`。

权限：仅本机读取10个NPZ中的C/Cold-Val/dates、day、night、truth、raw成员；NPZ本体和逐点序列的transfer_permission=none保持不变。允许提交不可逆的聚合指标、配对统计、聚合图和报告。若NPZ成员无法隔离Cold-Val，Codex必须停止。禁止读取其他域、Checkpoint、原始数据或Test；不训练、不推理、不预测、不重选E0。Final Test SEALED。

当前工作包已发布但尚未执行；Codex完成后由当前ChatGPT直接审阅GitHub派生结果，不需另开对话。详见[本轮日志](04_journal/2026/11/2026-11-27/ChatGPT/WP15B-COLDVAL-QUANT-DIAGNOSTIC-AUTHORIZATION-AND-WORKPACKAGE-20261127.md)。


## 2026-11-27 · 完整科研资产归档与ChatGPT复核长期政策生效

研究者明确批准：本RAFT私人仓库对符合政策范围的非Test开发实验，默认完整归档原始NPZ、真值/逐点预测/残差、模型Checkpoint、真实科研图件、代码、配置、日志、指标及ChatGPT可读CSV/JSON复核包，不再逐实验重复申请同类上传许可。

- 长期政策：[RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0](00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md)
- WP15-B当前授权：[FULL_ARTIFACT_ARCHIVE_AUTHORIZATION_V1.1](05_decisions/2026-11-27_WP15B_FULL_ARTIFACT_ARCHIVE_AUTHORIZATION_V1.1.md)
- 当前Codex入口：[WP15B Cold-Val诊断与完整资产归档V1.1](06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.1/START_HERE.md)
- 当前资产登记：[RESTRICTED_ASSET_ACCESS_REGISTER.csv](10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv)

当前登记276项：50项formal_run（完整NPZ、Checkpoint、SVG）、196项真实图件、30项既有PNG。研究者已授权本轮完整归档；资产本机SHA核验和Git上传尚待Codex执行。完整NPZ允许上传，但本轮分析仍只读C/Cold-Val指定成员。原始输入数据仍须有再分发权；Final Test SEALED；无新Fit/推理/预测授权。仓库已核验Private。

V1.0旧工作包/数据政策及原访问登记均保留为历史版本，当前权限以新决策和长期政策为准。二进制NPZ/PT须配套CSV/JSON复核包，避免仅有二进制链接无法直接复算。


## 2026-11-27 · WP15-B V1.1指标与绘图合同补全

V1.1工作包已补充独立`METRIC_SPEC_V1.0.md`与`PLOT_OUTPUT_CONTRACT_V1.0.md`，明确Bias/CenteredRMSE恒等式、振幅/相位、8段Lead、日内Ramp、P90/P95尾部、同Seed配对及ChatGPT逐点CSV/真实曲线输出要求。当前执行入口仍为`06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.1/START_HERE.md`。尚未运行Codex，资产上传待本机核验。


## 2026-11-27 · WP15-B V1.1最终发布Commit

完整资产授权、长期归档政策、更新后的276项访问登记及V1.1诊断工作包/指标/绘图合同已完成远端提交。V1.1工作包发布Commit：`0f98c5ff63129dbe7af669218a81de1e732e7a1f`。执行时仍须同步最新main并记录实际输入HEAD。资产上传和定量诊断尚未由Codex执行。


## 2026-11-27 · 通用标准采用与WP15-B V1.2
RAFT采用PRDFA通用标准V2.1（源Commit `3a7fa6db7811378d69f224205b1a863560e5a9aa`，blob `0034fae799b6e8ca2d0df271f46037204957b067`），不重复创建V2.2。WP15-B V1.1已由V1.2精选归档工作包取代：`06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.2/START_HERE.md`。10 NPZ全保留；Checkpoint/SVG按用途审计；196 PDF全部审计但不批量上传；既有10 PDF+30 PNG核验不重复；Cold-Val一份CSV、一份指标长表、默认5类组合图。V3.1/V1.2/10 Fit/Seed/E0不变，无新Fit/推理/预测授权，Final Test SEALED。


## 2026-11-27 · 常设资产授权与WP15-B V1.2.1
研究者已对RAFT私人仓库中全部用户拥有的项目科研资产授予GitHub提交及ChatGPT审阅常设授权，无需逐文件审批。当前资产登记是审计清单而非权限门禁。采用本地政策V1.2和WP15-B执行补充V1.2.1。Codex只生成最小完整证据包，必要核心文件全部提交，远端SHA核验后清理重复/临时/可重建文件。Final Test仍SEALED；不新增Fit/推理/预测。

## 2026-11-27 · WP15B Cold-Val定量诊断V1.2.1

输入e818c268354ec5d71f2736f40a4bb24afc1ed9ac。276项源哈希通过；10份原始NPZ、30份必要权重归档。14,400行逐点表、21,360行指标长表与五张组合图完成。E0 / NO_ENHANCEMENT继续有效。报告与审阅索引位于 10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1。Wind/Load pooled与逐日指标及Ramp差异已量化。未新增Fit、推理或预测，Final Test SEALED。远端验收见本批AUDIT_RECEIPT。


## 2026-11-27 · ChatGPT独立定量审阅 WP15-B V1.2.1

已从实际审阅索引读取10 Fit的完整逐点表和统一指标长表，并独立复算pooled/daily/macro-daily/Ramp指标；14,400行无重复，残差恒等式、时间槽、跨Fit真值/掩码及关键指标全部一致（差异不超过1e-9）。五张组合图已视觉审阅。

主要结论：E0 / NO_ENHANCEMENT保持；Wind/Load pooled R²掩盖逐日和Ramp动态不足，Load Ramp Pearson约0.145、Ramp幅值比约0.26–0.31、高Ramp尾部召回接近0；PV需分日照/夜间/边界分析，全天Ramp幅值比接近1掩盖日照Ramp低估、夜间伪波动和边界放大。E1/E2未通过冻结Val保护，E3/E4通过但未严格胜过E0。Cold-Val为连续五日、无Persistence对照，不能声称独立事件泛化或E0优于持续性基线。

完整审阅报告：`11_reviews/2026-11-27_CHATGPT_WP15B_V1.2.1_QUANTITATIVE_REVIEW.md`。本轮无新增Fit、推理、预测或Final Test访问；Final Test SEALED。


## 2026-11-27 · 目标专属动态建模与PV物理约束讨论

已核验WP14 V1.1.2使用Phys-v1.1-PVnonneg，WP15-B V1.2使用Phys-V3.1开发物理数据；两批正式Fit的PV历史输入、目标和Train-only scaler均基于非负/夜间归零数据。当前未闭环的是模型raw输出在训练损失和V/C选模中仍无PV物理投影；nonnegative/night_projected仅在预测后评价。V1.2.1本轮定量复核未读取这两个投影数组。下一阶段候选：Load局部多尺度动态残差、Wind多尺度天气条件动态与实际峰值/转折相位、PV物理约束输出及日照/过渡区动态。先只读复核现有投影输出，再做工程准备；候选3机制×双Seed共6 Fit仅为讨论方案，未冻结、未授权。Final Test SEALED。详见 `11_reviews/2026-11-27_CHATGPT_TARGET_SPECIFIC_DYNAMIC_MODELING_AND_PV_PHYSICS_REVIEW.md`。


## 2026-11-27 · WP15-B PV投影数组只读读取审计

研究者批准读取10个WP15-B V1.2 NPZ中的`C/Cold-Val/nonnegative.npy`和`C/Cold-Val/night_projected.npy`。GitHub main中10/10 NPZ存在，20/20指定成员成功解析，shape=(5,96,3)。10 Fit共4800个PV预测位置，590个正值在night_projected中被清零（12.29%）；E1 Seed42/3407分别36/187。仅读取授权的两个成员，未读取raw/truth/day/night/dates，因此尚不能评价投影后精度、日照误差或Ramp。无新Fit/推理/数据变更，Final Test SEALED。详见 `11_reviews/2026-11-27_CHATGPT_WP15B_PV_PROJECTION_ARRAY_READONLY_AUDIT.md`。


## 2026-11-27 · PV全分区配对审计与WP16三目标专属模块正式授权

研究者授权读取10个NPZ的C/Cold-Val raw/truth/day/night/dates。10/10 NPZ、70/70授权成员解析，未访问其他域/Test。PV宏平均MAE raw/nonnegative/night_projected：全天39.837/33.526/32.699；day84.937/84.937/84.937；transition25.024/22.048/22.048；night12.223/1.454/0；dayRamp19.958/19.958/19.958；night-transition boundary Ramp8.694/6.007/9.697。结论：后处理修复夜间/负值，但不改善day动态，硬night mask可能恶化边界Ramp。审计见 `11_reviews/2026-11-27_CHATGPT_WP15B_PV_PROJECTION_FULL_METRIC_AUDIT.md`。

研究者同时明确授权WP16-TSM三个目标专属模块工程准备通过后，直接运行LD-1、WD-1、PV-1各Seed42/3407共6个正式Train-only Fit；不需逐模块重复批准。工作包：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/`。Codex工作区尚未可用，故工程实现/Fit尚未启动；本轮不宣称运行完成。Final Test SEALED。


## 2026-11-27 · WP16-TSM新窗口恢复与Codex执行接续

本轮初始main HEAD：`2afa78c3226b8298fda540b000089431b6f0ff86`。已读取核心治理/接续文件、PROJECT_BINDINGS、CURRENT_RUN_STATUS、PRDFA V2.1采用说明、RAFT归档政策V1.2、WP16 START_HERE/CODEX_TASK/PROTOCOL及WP15-B最新诊断审阅。

WP15-B V1.2/V3.1仍为10/10 Fit完成、正式选择E0 / NO_ENHANCEMENT。Wind/Load局部Ramp能力不足，PV存在日照/夜间/边界差异；PV投影审计最新修正的夜间Ramp宏平均为2.465。

WP16-TSM已获研究者授权：LD-1、WD-1、PV-1分别Seed42/3407，共6 Fit；前提是工程门禁和协议门禁通过。Final Test SEALED，不允许超参搜索、追加Seed或自动组合。

Codex原任务书输入Commit 0de0a55为历史工作包锚点，本轮实际输入HEAD为2afa78c。新增执行补充：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/CODEX_EXECUTION_ADDENDUM_20261127.md`。Codex必须核对PV raw/projected选模冲突、PV raw违规辅助损失公式/权重、Load趋势残差与Ramp监督配置、Wind天气条件与辅助头权重。未在冻结协议/源码中找到唯一值时不得猜测，阻断受影响模块Fit。

本轮未能通过ChatGPT侧Codex工作区接口确认本机工作区或Runner状态；不据此声称无Runner。未启动Codex、Fit、预测或推理；Final Test未访问。逐轮日志：`04_journal/2026/11/2026-11-27/ChatGPT/WP16-TSM-CONTEXT-RESTORE-AND-CODEX-ENGINEERING-HANDOFF-20261127.md`。


## 2026-11-27 · WP16人工运行权限纠正与寒潮目标定位

研究者最新明确：WP16正式实验由研究者本人运行，Codex只完成工程准备和正式运行命令交付。Codex不得启动正式Fit/训练、正式Val/Cold-Val推理评价或Checkpoint选择；工程门禁通过后状态为ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。该决定覆盖此前允许Codex自动运行6 Fit的文字。决策：`05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md`。

WP16研究定位为“全天气Train训练、寒潮Cold-Val优先选择的目标专属动态预测”。Train 344天全域窗口拟合，标签台账含12个ECF阳性日、328个阴性日、4个未知日；不做寒潮加权/子集训练，没有显式寒潮事件/严重度/阶段编码。Cold-Val为12-13至17连续五天；七日Val=5个Cold-Val日+2个Aux日，不是广泛正常天气验证；五天不是五个独立寒潮事件。故不得称寒潮专属或跨事件寒潮泛化模型。科研审阅：`11_reviews/2026-11-27_CHATGPT_WP16_COLD_PRIORITY_SCOPE_REVIEW.md`。

WP16 START_HERE/CODEX_TASK/PROTOCOL/CODEX_EXECUTION_ADDENDUM均已增加人工运行覆盖条款。本轮未启动Codex或任何正式实验，未访问Final Test；Final Test SEALED。逐轮日志：`04_journal/2026/11/2026-11-27/ChatGPT/WP16-HUMAN-RUN-ONLY-AND-COLD-PRIORITY-CLARIFICATION-20261127.md`。

## 2026-11-27 · WP16工程准备核验

输入787f1d984007f8b354712b550a9cef1f8d734e97。LD/WD/PV协议均有未冻结定义，PV另有raw/projected选择冲突。公共接口、真实B0与Train-only预检见13_reports/wp16/ENGINEERING_20261127。完整模块与正式Runner标记FIT_BLOCKED_PROTOCOL_GAP；不能宣称ENGINEERING_READY。六项矩阵保持，正式Fit=0、真实Backward/更新=0、Val/Cold正式评价=0，Final Test SEALED。后续由研究者冻结缺项后继续工程准备，正式运行仍只由研究者本人执行。



## 2026-11-27 · WP16工程准备独立审阅

最新审阅输入HEAD：`c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c`。当前不可正式Fit：LD/WD/PV科学定义未冻结，新增网络未实现；公共B0测试不等于模块验收。状态维持`ENGINEERING PARTIALLY COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。审阅报告：`11_reviews/2026-11-27_CHATGPT_WP16_ENGINEERING_READINESS_REVIEW_AND_FREEZE_PROPOSAL.md`；逐轮日志：`04_journal/2026/11/2026-11-27/ChatGPT/WP16-ENGINEERING-READINESS-REVIEW-20261127.md`。

安全status命令只输出静态状态，不检查实时进程；formal/resume当前被拒绝。WP15-B 10 Fit约5:23:04，单Fit约30–35分钟；WP16六Fit若同速约3:00–3:27，模块开销未知，暂预留4–5小时并要求完成模块后做100–200步合成benchmark。第6节协议候选仍为PROPOSAL ONLY / NOT FROZEN，不能由Codex自行冻结。下一步先由研究者确认/修改协议候选，再让Codex清理文档冲突并实现模块。Final Test SEALED。


## 2026-11-27 · WP16机制与极端低温研究主线再审阅
研究者质疑轻量WP16仅为目标残差/特征拼接/损失修改，且寒潮侧重仅体现于验证。复核B0实际源码、WP15-B定量诊断及H05/H07：B0已具备扩张TCN、未来天气编码和目标专属decoder；新池化残差模板可能再次丢失时间位置，WD无专属相位建模，PV物理投影非低温特有；E2 Ramp MAE下降但幅值收缩加剧。旧WP15-A有62/68普通日Load幅值压缩，不能与V3.1直接配对，当前Cold-Val连续五日、Aux两日非独立普通域。当前WP15-B/WP16没有显式低温过程输入或加权，历史天气检索曾尝试但不是已证实低温专属机制。
ChatGPT建议暂不冻结/运行上一轮V0.2六Fit，先将一般动态与低温过程条件化作为可辨识的研究轴，考虑保留H96时间轴的目标动态解码和共享C/R过程状态；E0/D/C/D+C仅为候选，未获批准，不修改冻结协议。既有预检/历史结果保留；当前ENGINEERING_PARTIALLY_COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED，Fit=0（本轮），Final Test SEALED。详细审阅：`11_reviews/2026-11-27_CHATGPT_WP16_COLD_CENTRIC_MECHANISM_REASSESSMENT.md`；日志：`04_journal/2026/11/2026-11-27/ChatGPT/WP16-COLD-CENTRIC-MECHANISM-REASSESSMENT-20261127.md`。


## 2026-11-27 · 极端低温过程感知下一阶段总体研究方案
研究者明确支持连续严重度加权、时变低温过程编码、条件化动态预测，方向已确认但具体方案/执行未批准。新候选 06_workpackages/wp17_cold_process_aware/WP17-CPA-RESEARCH-V0.1-20261127/RESEARCH_PLAN_V0.1.md，方向记录 05_decisions/2026-11-27_COLD_PROCESS_CENTRIC_RESEARCH_DIRECTION.md，逐轮日志 04_journal/2026/11/2026-11-27/ChatGPT/WP17-COLD-PROCESS-RESEARCH-PLAN-20261127.md。建议WP17（暂定编号）以I/C/R/持续/恢复状态序列、有界Train-only权重、保留时间轴的D动态基座、S-add与FiLM条件化对照为主，五新臂×双Seed=10 Fit仅建议；V3.1、E0历史正式选择不改，旧WP16建议暂缓、证据保留。下一步一次性P0只读审计须明确授权，随后冻结唯一协议；Codex只工程准备，研究者手动正式运行。当前无新执行授权，Final Test SEALED。


## 2026-11-28 · WP17三项研究内容驱动的实验协议与Codex任务书V0.2
研究者指出V0.1五臂矩阵没有充分对应内容一（多尺度过程量化/状态编码）、内容二（连续严重度加权）、内容三（低温条件化动态预测）。ChatGPT已核验WP15-B E0正式结果及B0源码，决定V0.2不另设D一般动态基座，统一以正式E0为共同基线。新矩阵：E0、P-F、P-E、P-M-S、P-M-T、W-B、W-C、P-M-T-W-C；E0复用，新增7组×Seed42/3407=14 Fit。详细候选协议：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/RESEARCH_EXPERIMENT_PROTOCOL_CANDIDATE_V0.2.md；Codex P0只读任务书：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/CODEX_P0_READONLY_TASKBOOK_V0.2.md；入口：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/START_HERE.md；阶段门禁与图件合同同目录。状态PROTOCOL_CANDIDATE / NOT_FROZEN / P0_NOT_AUTHORIZED / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。当前仅准备工作包，未执行P0、Codex、Fit、真实模型前向或Test访问。V3.1及E0正式结果不变，Final Test SEALED。逐轮日志：04_journal/2026/11/2026-11-28/ChatGPT/WP17-EXPERIMENT-PROTOCOL-AND-CODEX-TASKBOOK-V0.2.md。


## 2026-11-28 · WP17 V0.2.1同位置机制对照修订
发现P-E若在Decoder输入拼接、P-M若在Decoder输出调制，会同时改变机制和接入位置，产生结构混杂。V0.2.1统一P-F/P-E/P-M-S/P-M-T在B0目标Decoder输出隐藏特征之后、原预测头之前接入；P-F/P-E使用拼接+1×1投影，P-M使用FiLM调制。V0.2原件保留，当前入口和Codex P0任务书改为引用V0.2.1。状态仍为PROTOCOL_CANDIDATE / NOT_FROZEN / P0_NOT_AUTHORIZED / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。无P0、Fit、模型前向或Test访问。详情见04_journal/2026/11/2026-11-28/ChatGPT/WP17-EXPERIMENT-PROTOCOL-AND-CODEX-TASKBOOK-V0.2.md。


## 2026-11-28 · WP17 V0.2.2正文一致性修订
核验V0.2.1时发现正文仍有旧的Decoder输入拼接表述，与同位置修订说明冲突。V0.2.2已统一P-F/P-E/P-M-S/P-M-T在B0目标Decoder输出隐藏特征之后、原预测头之前接入；P-F/P-E拼接+1×1投影，P-M使用FiLM。V0.2和V0.2.1保留历史；当前推荐协议及P0任务书入口指向V0.2.2。状态仍为PROTOCOL_CANDIDATE / NOT_FROZEN / P0_NOT_AUTHORIZED / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。未执行P0、Fit、模型前向或Test访问。详见04_journal/2026/11/2026-11-28/ChatGPT/WP17-EXPERIMENT-PROTOCOL-AND-CODEX-TASKBOOK-V0.2.md。


## 2026-11-28 · WP17 V0.3研究设计重构与RAFT状态澄清
研究者指出V0.2.2的14-Fit简单递进矩阵偏离此前三项研究内容，且遗漏多尺度历史tokens、未来Query Cross-Attention与低温条件化动态响应。V0.3已重构为E0复用、D、D+S、W第一阶段共6 Fit，若D+S与W均稳定增益再做D+S+W×2 Fit；不做简单序列拼接和二元寒潮权重。RAFT未放弃，旧WP14/WP15-A通用检索在旧划分整体未优于B0；原RAFT没有显式低温过程状态，可能是原因之一但不是唯一原因。完整V1.4.1 R1/R2仍未正式完成，建议在低温感知基线稳定后单独研究faithful/cold-aware retrieval。V0.2.2及旧P0任务书已取代，不得执行。V0.3仅为候选，未授权P0/P1/Fit/Test。详情见04_journal/2026/11/2026-11-28/ChatGPT/WP17-V0.3-RESEARCH-DESIGN-AND-RAFT-STATUS-20261128.md。


## 2026-11-28 · WP17-CPA V1.0研究者批准与Codex工程准备授权
研究者批准完整低温过程感知研究主线及第一阶段D/D+S/W×Seed42/3407共6个新增Fit，E0复用WP15-B V1.2正式结果；RAFT保留为后续方向。批准Codex执行P0只读审计和P1工程准备；正式Fit由研究者手动启动，Codex不得启动。V1.0工作包路径：06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/START_HERE.md。协议包含I/C/R/D/U八维状态、全局15分钟相位对齐、480状态槽因果编码、连续严重度权重、233历史Tokens与未来96 Query Cross-Attention、状态条件Query及目标专属FiLM。不得简化机制或擅自改变矩阵；P0/P1遇冲突必须阻断。Final Test SEALED。逐轮日志：04_journal/2026/11/2026-11-28/ChatGPT/WP17-CPA-V1.0-APPROVAL-AND-ENGINEERING-PREP-20261128.md。


<!-- Preserved local historical recovery checkpoint b64d88b; superseded by subsequent recovery receipt. -->

## 2026-11-28 · WP17-CPA V1.0 接续受阻（本机记录，远端未同步）

本机输入 c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c；ls-remote观察远端main为92ee022f053d8fe6489ed62ddc5abc70c25adc5a，但两次fetch均curl52失败，尚未合并远端事实。本机缺少WP17正式工作包，P0仓库/任务绑定BLOCKED，其余审计未执行；协议未冻结，P1未启动，不宣称ENGINEERING_READY。详见04_journal/2026/11/2026-11-28/Codex/WP17-CPA-V1.0-RECOVERY-BLOCKED.md。用户已授权P0及全PASS后P1；正式六Fit仍由研究者另行手动启动，Codex未启动；Final Test SEALED。本段是独立本地失败检查点，恢复同步后须与远端新事实合并再推送，不能当作远端归档成功。

## 2026-11-28 · WP17恢复与P0通过（当前覆盖层）

通过临时使用系统本机代理恢复Git。已整合远端d2a06c87b42b0cb497f3aca63e87237083c42861与本机b64d88b，合并Commit b5a308bf3d3a0ef285317543c9783bb03ad2ab57；原失败报告及备份分支保留。八份正式WP17文件核验一致。P0 A–G PASS，详见13_reports/wp17_cpa_v1/P0_20261128/P0_READONLY_AUDIT_REPORT.md及SHA清单。冻结标记位于V1.0工作包PROTOCOL_FREEZE_P0_20261128.json，候选正文未修改。P1按原授权接续，尚未验收完成；正式Fit=0，真实模型forward/backward/更新=0，Final Test SEALED。此前同步阻断记录为历史事实，现已解除。
## 2026-11-28 · WP17 P1工程验收与人工运行交接（当前有效）

恢复前b64d88be39610c14c16ee1798ca2d7c432b402b4已备份并作为合并祖先保留，原失败报告字节不变。远端输入d2a06c87b42b0cb497f3aca63e87237083c42861；合并b5a308bf3d3a0ef285317543c9783bb03ad2ab57；P0检查点9658216940e516d80bb280f69a066b7ca7446659已推送回读。P0 A–G PASS，协议冻结标记已绑定未改正文。P1 D/D+S/W完整机制、六Fit身份及初始化、训练/恢复/评价/诊断/绘图接口完成；合成机制、梯度、因果边界、原子恢复及三臂各100步Batch32 Benchmark完成。完整验收与范围见13_reports/wp17_cpa_v1/P1_20261128/ENGINEERING_ACCEPTANCE_REPORT.md，最终发布核验见同目录RELEASE_VERIFICATION.json；命令见RUN_COMMANDS.md；源码07_src/wp17_cpa_v1，配置08_configs/wp17_cpa_v1，测试09_tests/wp17_cpa_v1，合成图与清单12_figures/wp17_cpa_v1/SYNTHETIC。最终Output Commit以Git回执为准。

状态ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。六Fit纯训练合成估算约4.95小时，验证/Probe/保存/绘图另计，建议预留8小时；峰值分配显存约293MiB。正式Fit启动仍仅限研究者本人；Codex未执行formal或resume命令。真实Train/Val模型forward/backward/Optimizer.step=0；Final Test持续SEALED、载荷读取=0。未生成正式预测曲线。历史WP16及早期同步阻断状态不覆盖本段当前事实。
## 2026-11-28 · 每轮归档规则再次确认

已实时核验远端main输入0b8ffc696feecee313ade605cea7a72b22ddbeb9，上一轮WP17 P0/P1成果已推送归档。每轮工作及回复（含简短确认）均须科研日志、HANDOFF/必要状态更新、实际提交和远端回读；规则持续有效。本轮确认日志：04_journal/2026/11/2026-11-28/Codex/WP17-ARCHIVE-CONFIRMATION.md。当前仍ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO；未新增实验执行，Final Test SEALED。


## 2026-11-28 · WP17 V1.0 ChatGPT正式运行前审阅
已核验远端81dfca0、P0冻结标记、P1源码与合成证据；核心D/DS/W训练方案符合协议，建议研究者本人使用原f73040e2… release启动六Fit（先status核验），Codex不得启动。无新增Fit/协议/release修改。C槽Probe与最后训练epoch在线统计错配、E0严重度分层配对缺项及敏感性摘要需要正式运行后补证，非训练阻断，不重训；Cold-Val严重度均值.9830、Aux=1，分层解释受限。纯训练合成估计4.95h，预留8h。11_reviews/2026-11-28_CHATGPT_WP17_V1.0_PRELAUNCH_REVIEW.md；04_journal/2026/11/2026-11-28/ChatGPT/WP17-V1.0-PRELAUNCH-REVIEW-20261128.md。当前未启动，Fit=0/6按Codex报告，Final Test SEALED。


## 2026-11-28 · WP17证据保全与效率判断
本轮核验远端bb043f09a46d05fdb6010f63ccd95f28dbe14d03，未见五项诊断修复新提交；本机实际运行状态未知。建议不改冻结release、不重做P0/P1；先status，研究者本人按既有命令启动/恢复。保留C/V/LAST、E0预测、逐点预测及完整机制数组。正式运行后集中补证任务已登记（固定C槽Train-only Probe、E0分层配对、严格条件路径依赖诊断、未截断低温状态分析、双Seed证据矩阵），独立路径不改原完成回执；待研究者授权执行真实开发编码/推理，无新增Fit。提速收益未测，4.95h纯训练为合成估计，8h为规划，不因猜测修改release。11_reviews/2026-11-28_CHATGPT_WP17_POSTFIT_EVIDENCE_AND_EFFICIENCY_DECISION.md；04_journal/2026/11/2026-11-28/ChatGPT/WP17-EVIDENCE-RETENTION-AND-EFFICIENCY-DECISION-20261128.md。Final Test SEALED。


## 2026-11-29 · WP17人工启动前置检查失败
用户PowerShell截图：status成功，六Fit NOT_STARTED、lock=false、owner=null、Final Test SEALED。formal在campaign_wp17.py verify_release第32行启动git merge-base子进程时WinError2；失败早于OUT.mkdir和任何Fit。远端源码核对表明最可能为git.exe不在Python继承PATH；Codex仍需检查ROOT cwd并修复Git绝对路径发现，保留ancestry门禁。无需resume；不得重试旧formal命令，等待Codex最小修复、Windows合成验收、重算Release SHA并签发新命令。未发生真实训练/预测/更新，Final Test SEALED。详见11_reviews/2026-11-29_CHATGPT_WP17_LAUNCH_PREFLIGHT_FAILURE.md；04_journal/2026/11/2026-11-29/ChatGPT/WP17-LAUNCH-PREFLIGHT-FAILURE-20261129.md。

## 2026-11-29 · WP17 Windows Git启动预检修复（当前有效）

Task ID WP17-GIT-PREFLIGHT-FIX-20261129；输入c3760b8ad75aeebd709a2ea09db14681c1ef5f5e。仅修复verify_release的Git发现与ROOT/工作树/祖先门禁错误分类；优先shutil.which，回退Windows常见位置及当前用户Codex内置Git，以绝对路径调用，不跳过祖先检查。7项合成Git验收PASS。当前ROOT为预期仓库根目录；研究者失败进程PATH未保存，故不伪称已还原该进程环境。模型、数据、矩阵、初始化、E0、选模和训练预算未改变。

重新签发Release SHA256：b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a；旧f73040e2…启动签发值已被取代。完整报告、SHA清单、Windows测试和当前formal/resume/status命令：13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129/。状态ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。Codex未运行formal/resume、真实forward/backward、Optimizer更新或Test载荷读取；Final Test SEALED。正式运行仍由研究者本人执行；此前失败在Fit之前，首次启动应使用新formal命令。后续诊断补证仍按既定权限，非本轮修复范围。

## 2026-11-29 16:18 HKT · WP17人工运行进度只读核验

Task WP17-PROGRESS-20261129；Input 398ff8bd9673c9df38ce807a17508b63baf7386a。研究者已亲自启动release b05c20f5…；只读进程6796存在。D-S42 COMPLETE回执存在、20轮；D-S3407 LAST提交11/20轮；DS/W四Fit未开始。累计31/120轮（轮数25.8%，不等同耗时比例），正式总体状态FORMAL_RUNNING / FIT_COMPLETE=NO。D实测均值约153–155秒/轮；以近期D耗时和合成DS/D、W/D速度比例估算剩余约4.12小时，中心完成时间20:26 HKT，另留导出绘图和速度波动余量，建议预留到21:30左右。非保证完成时间，DS/W尚无实测轮时。

监控快照：13_reports/wp17_cpa_v1/PROGRESS_20261129/SNAPSHOT.json。本轮仅读取现有LAST训练元数据、日志和回执；无模型计算、训练更新、formal/resume调用或Test载荷读取。正在运行的10_experiments/WP17-CPA及其12_figures输出保留未跟踪状态，待稳定运行检查点/完成后专门核验归档，不暂存变化中的实验资产；运行源码、配置、Release、Checkpoint均未修改。Final Test SEALED。


## 2026-11-29 · WP17轮数合同确认

当前冻结协议规定六个新增Fit各20轮，不做EarlyStopping；最终V/C分别从完整20轮中选择验证最低且同分最早的Checkpoint，并非固定第20轮。E0不重训。本轮仅解释合同、无实验改动；详见04_journal/2026/11/2026-11-29/Codex/WP17-EPOCH-CONTRACT-CONFIRMATION.md。既有运行继续，Final Test SEALED。

## 2026-11-29 · WP17六Fit完整结果归档

输入60d91a49997eb87455aeda2429d806ade7a6b570。六Fit各20轮、总120轮/120840次更新及原COMPLETE的输出/图件SHA通过；C/V最早最低选择与保存日志一致。已构建32,256行E0/D/DS/W双Seed双槽全7日三目标逐点CSV，真值/日期/TrainSD/掩码配对通过；独立指标、全模型严重度分层、保存敏感性复算、完整数值资产、C/V/LAST权重和图件均归档。审阅唯一入口：10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/ARCHIVE_REVIEW_20261129/CHATGPT_REVIEW_INDEX.md；含原始资产映射、SHA与复算脚本说明。开发独立NPZ已按原字节归档02_data/wp17_cpa_v1，不涉及年度含Test母本。小权重按普通Git字节保存，运行输出禁止换行转换以保留原完成SHA。锁/陈旧OWNER进程信息不作为科研核心资产提交，保留本机未删除。

状态FIT_COMPLETE=6/6 / RESULTS_ARCHIVED / SCIENTIFIC_REVIEW_REQUIRED。Cold-Val均值E0=.1088728740、D=.1131889458、DS=.1409084889、W=.1125651038；仅W3407通过12项保护，W两Seed方向混合，不能自动晋级或组合。原在线Probe和zero-Z/reverse-time解释限制明确登记，严格固定C编码诊断属于新的另行授权计算，不冒充本轮已完成，也不缺其必要原资产。本轮只核验及对保存输出复算，不训练、不新增真实推理、不改变协议/冻结实现、不访问Final Test。Final Test SEALED。


## 2026-11-30 · V1.0.1 authorization metadata consistency note
The current V1.0.1 package has a stale pre-authorization status string in the headers of `RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.1.md`, `CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md`, and `TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md` (they still display `EXECUTION_NOT_AUTHORIZED`). This is superseded by the later explicit researcher authorization recorded in `EXECUTION_AUTHORIZATION_V1.0.1.json` (`AUTHORIZED_BY_RESEARCHER`, `codex_execution=AUTHORIZED`), `05_decisions/2026-11-29_WP17_R1_V1.0.1_EXECUTION_AUTHORIZATION.md`, the latest `HANDOFF.md`, and `START_HERE.md`. The effective state is P0–P3 EXECUTION_AUTHORIZED; Codex must follow the authorization JSON and unified execution prompt, must not ask again for the same authorization, and must not rewrite the frozen protocol/taskbooks merely to change their historical header labels. This note records the inconsistency; it does not change any experimental boundary.

## 2026-11-30 · HRET历史检索精选四图V1.0.1完成

Task RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130；输入cdf7170c6e5ff04139afa1efaceaed48bc46d64a；main。状态FIGURES_COMPLETE：F01原Top20完整足迹贪心选择1/4/5/9/18；F02 D4-PV daylight109点五指标与三日RMSE（11-28正例，11-29/30反例完整）；F03三日D4-PV多样性，F04 WP10 Multi九条目标日期记录。每图PNG300dpi+SVG，合成验收与四图视觉检查PASS，8个绑定源SHA全匹配。报告13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md；图件12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/；Manifest/回执/原始资产审计位于同后缀10_experiments目录。可复算输入子表和完整负面结果表均归档。

WP10本机Value数组存在，但完整Query/Key轨迹及物理映射未认证；WP14已存在222565746字节LFS表为候选元数据，无逐点轨迹。按批准合同F01时间足迹、F02指标回退，不伪造曲线、不自动下载LFS。图件是历史retrieval-only/Oracle条件精选，不是端到端H96收益或稳定泛化结论。D4-Wind高重叠、D4-Load缺行、WP15-A B2独立辅助与正式B0总体选择差异保留报告。Fit/training/forward/backward/optimizer update/retrieval recomputation/Test access均0；Final Test SEALED。WP17-R1独立，未启动或干扰；原OWNER.json保留未跟踪不动。输出Commit以实际Git回执为准。
