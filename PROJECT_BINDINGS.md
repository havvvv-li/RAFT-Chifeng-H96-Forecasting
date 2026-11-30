# CURRENT ACTIVE OVERLAY · 2026-11-30 · Project identity correction

The current conversation and this repository concern RAFT-Chifeng-H96 extreme-low-temperature Wind/PV/Load H96 forecasting.
PRDFA-CfN is a separate research line. The user's earlier mention of PRDFA-CfN in this conversation was a slip and must not be treated as a project mapping request.

Formal repository binding remains:
- Project: RAFT-Chifeng-H96
- Active research package: WP17-CPA V1.0 / WP17-R1 V1.0.1
- Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`, private, branch main

Do not merge PRDFA-CfN/CPADS files, status, or conclusions into this repository.
---
# CURRENT ACTIVE OVERLAY · 2026-11-30 · Project binding and scope clarification

User's stated topic in this window: PRDFA-CfN extreme-low-temperature Wind/PV/Load H96 forecasting.
User-designated formal archive: `havvvv-li/RAFT-Chifeng-H96-Forecasting`, Private, main.
Current repository-bound formal work package: WP17-CPA V1.0 / WP17-R1 V1.0.1 under `06_workpackages/wp17_cold_process_aware/`.

Do not assume CPADS V2.2.1/V2.2.2 context belongs to this repository until a concrete path, commit, or explicit project mapping is supplied and verified. Current active repository files and recent commit messages do not establish that mapping.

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

# CURRENT ACTIVE PROJECT BINDING · 2026-11-28

## WP17接续运行覆盖层 · 2026-11-28
- Codex本机同步阻断：本机Input c34c64e；远端main经ChatGPT连接器核验为92ee022；本机fetch因DNS/curl52失败，WP17工作包未落地本机。
- P0-A：BLOCKED_REPOSITORY_SYNC；P0-B–G：NOT_EXECUTED；P1：NOT_STARTED。远端工作包本身存在且已由ChatGPT连接器读取。
- Codex本机失败检查点b64d88b据报告未推送；必须备份并与远端main安全整合，禁止强推/重置。
- P0/P1授权保留；正式Fit 0/6、由研究者手动启动；Final Test SEALED。


- 当前研究工作包：WP17-CPA V1.0，唯一入口 06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/START_HERE.md。
- 研究主线：多尺度极端低温过程表征＋连续严重度感知学习＋低温过程条件化的多尺度动态协同预测；RAFT保留为后续低温知识检索增强方向。
- 第一阶段：E0复用WP15-B V1.2正式Seed42/3407结果；新增D、D+S、W各Seed42/3407，共6 Fit。Fit注册表见WP17 V1.0/FIT_REGISTRY_V1.0.csv。
- P0只读审计、P1工程准备已授权；Codex不得启动正式Fit。P1通过后由研究者本人手动运行6 Fit。Final Test SEALED。
- 数据/训练基础合同仍继承V3.1与WP15-B V1.2；不得将WP17候选误认为已运行或已证明有效。

---

# 项目绑定表

- 项目：RAFT 赤峰 2022 风电、光伏、负荷 H96 日前预测。
- 私人仓库：[havvvv-li/RAFT-Chifeng-H96-Forecasting](https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting)，默认分支 main。
- 原冻结工程：D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123。独立归档：D:/codex code/RAFT-Chifeng-H96-Forecasting。
- 当前协议：WP15-B-PREP V1.2 与 V1.2 双 Seed 正式补充条款，统一 SPLIT V3.1。历史 R1、WP11、WP14、WP15-A 口径按版本保留，详见 [证据索引](00_governance/HISTORICAL_EVIDENCE_INDEX.csv)。
- V3.1：Train 01-01～12-10，Context 12-11～12-12，Val 12-13～12-19，Cold-Val 12-13～12-17，Final Test 12-20～12-31 封存。H96、L720、15 分钟，验证前一日 23:45 起报，训练 32,209 个 stride=1 窗口、96 个相位。开发 Oracle 天气只用于离线研究。
- 当前矩阵：E0–E4 × 42/3407 共十项，E0 从头拟合；Batch 32，20 Epoch。V/C 分别按全 7 日 / 冷 5 日 raw normalized MSE；同 Seed E0 C 在 7 日 Val 上作 1.05 保护，允许 E0 胜出。2026 与 123 留待未来另行任务。
- 授权与实况：[CURRENT_RUN_STATUS](00_governance/CURRENT_RUN_STATUS.md)。本轮只获准初始化与合规迁移。初始化不授权任何实验、解封或新增预测。
- 母版规则 Commit 471df2669731493979d568a3bfa6dd7b52f0db63，工作包 Commit e63e608aa0015eec5adb288ecc3989ed2af10f65。[工作包快照](06_workpackages/governance/WP_COLLABORATION_REPLICATION_V1.0/START_HERE.md)。
- 受限或缺失证据：[登记](00_governance/UNRESOLVED_EVIDENCE_REGISTER.md)。

- 历史科研：13_reports/research-history/V1.0/README.md；有效协议：03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/01_WP15_B_PROTOCOL_V1.2.md + 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/V1.2_DUAL_SEED_ADDENDUM.md；注册表 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/FIT_REGISTRY.csv。治理不新增实验授权，0/10是本机核验时点状态。


## 2026-11-26 · 当前状态覆盖层（保留历史快照）

以下状态依据 main `07045eee0cae03da102f80b798559af054aa09a1` 及后续正式结果报告/Codex审计回执核验，覆盖上文初始化时点的“0/10、仅初始化与迁移”状态描述；原记录保留为历史事实，不删除：

- WP15-B V1.2 / SPLIT V3.1：E0–E4 × Seed42/3407共10/10 Fit完成，每Fit 20 Epoch，总200 Epoch、201,400次已提交更新，70/70输出SHA核验。
- 正式选模：E0 / NO_ENHANCEMENT。E1–E4未形成满足冻结保护与Cold-Val排序规则的稳定综合增益。
- 图件：196份真实PDF/1753页，180/180预测诊断图验收；E1两条独立分支轨迹未保存。真实PDF/预测NPZ/Checkpoint等按访问登记留在本机。
- 当前无新增Fit/推理/Test访问授权；Final Test 2022-12-20—12-31 SEALED。
- 下一步建议为研究者批准后的本机只读曲线诊断；未授权前不启动Codex工作。


## 2026-11-27 · Cold-Val只读定量诊断授权覆盖层

研究者已批准WP15-B V1.2现有Cold-Val数组只读诊断。仅允许本机读取10个Fit NPZ中的C/Cold-Val/dates、day、night、truth、raw；允许提交非可逆聚合统计、聚合指标图、报告、审计回执和代码供ChatGPT审阅。NPZ本体及逐点序列外传仍禁止。工作包：`06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.0/START_HERE.md`。当前未执行；不训练、不推理、不预测、不访问Test，Final Test SEALED。


## 2026-11-27 · 完整科研资产归档长期授权覆盖层

本RAFT私人仓库现采用`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`：符合范围的非Test开发实验默认归档完整NPZ、真值/预测/残差点数组、Checkpoint、真实科研图件、代码、配置、日志、指标和ChatGPT可读CSV/JSON复核包；不再逐实验申请相同类别上传许可。新源数据仍须核验再分发权，Final Test继续SEALED，秘密/个人敏感信息不上传。

WP15-B V1.2当前完整资产上传授权见`05_decisions/2026-11-27_WP15B_FULL_ARTIFACT_ARCHIVE_AUTHORIZATION_V1.1.md`，执行入口见`06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.1/START_HERE.md`。访问登记276项，Codex上传尚未执行。完整NPZ归档许可不改变本轮Cold-Val分析读取范围。


## 2026-11-27 · 通用科研归档标准V2.1
RAFT采用PRDFA V2.1，源版本见`00_governance/UNIVERSAL_RESEARCH_STANDARD_V2.1_ADOPTION.md`；本地政策V1.1。批次级结构化结果、精选图件、复现状态和临时文件默认不入库按V2.1执行。WP15-B当前V1.2工作包。


## 2026-11-27 · WP16-TSM当前执行绑定

- 本轮初始main执行锚点：`2afa78c3226b8298fda540b000089431b6f0ff86`（Codex执行时仍须再次同步HEAD）。
- WP16工作包：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/`。
- Codex任务ID：`WP16-TSM-ENGINEERING-AND-6-FITS-20261127`。
- 模块：LD-1 / WD-1 / PV-1；注册Seed：42、3407；总计6 Fit。
- 研究者授权条件：模块工程准备、合成测试、真实数据只读前向及协议门禁通过后，按原授权执行；不得重复索要逐模块许可，也不得自行填补未冻结科研参数。
- 发现协议歧义时标记受影响模块FIT_BLOCKED_PROTOCOL_GAP；不得启动该模块正式Fit。
- 继承：V3.1、L720/H96、15min、Train-only scaler/差分统计、Oracle-weather；Final Test SEALED。
- 执行补充：`06_workpackages/wp16_target_specific_modules/WP16-TSM-V0.1-20261127/CODEX_EXECUTION_ADDENDUM_20261127.md`。


## 2026-11-27 · WP16人工运行绑定（当前有效）

- 执行权限：Codex工程准备Only；研究者本人负责正式Fit运行。
- Codex禁止：正式训练/Fit、Val/Cold-Val正式推理与评价、Checkpoint选择、Test访问、后台/Actions自动启动。
- Codex必须交付：工程门禁、合成测试、有限Train只读前向、资源/恢复审计、绘图脚本、正式PowerShell启动命令、dry-run、恢复/状态/停止命令。
- 完成状态：`ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。
- WP16研究定位：全天气训练、Cold-Val优先选择；非寒潮专属过程感知模型。
- 当前决策：`05_decisions/2026-11-27_WP16_ENGINEERING_ONLY_HUMAN_RUN_CLARIFICATION.md`；审阅：`11_reviews/2026-11-27_CHATGPT_WP16_COLD_PRIORITY_SCOPE_REVIEW.md`；日志：`04_journal/2026/11/2026-11-27/ChatGPT/WP16-HUMAN-RUN-ONLY-AND-COLD-PRIORITY-CLARIFICATION-20261127.md`。

## 2026-11-27 · WP16工程准备核验

输入787f1d984007f8b354712b550a9cef1f8d734e97。LD/WD/PV协议均有未冻结定义，PV另有raw/projected选择冲突。公共接口、真实B0与Train-only预检见13_reports/wp16/ENGINEERING_20261127。完整模块与正式Runner标记FIT_BLOCKED_PROTOCOL_GAP；不能宣称ENGINEERING_READY。六项矩阵保持，正式Fit=0、真实Backward/更新=0、Val/Cold正式评价=0，Final Test SEALED。后续由研究者冻结缺项后继续工程准备，正式运行仍只由研究者本人执行。



## 2026-11-27 · WP16当前审阅状态（覆盖此前工程就绪表述）

WP16仅公共B0预检部分完成；LD/WD/PV新增模块实现、模块级测试、正式Runner及资源预算未完成。状态`ENGINEERING PARTIALLY COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO`。协议冻结候选见`11_reviews/2026-11-27_CHATGPT_WP16_ENGINEERING_READINESS_REVIEW_AND_FREEZE_PROPOSAL.md`，尚未获研究者确认，不得作为正式协议执行。status脚本只输出静态状态，formal/resume当前拒绝。Final Test SEALED。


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

## 2026-11-28 · WP17 P1工程验收与人工运行交接（当前有效）

恢复前b64d88be39610c14c16ee1798ca2d7c432b402b4已备份并作为合并祖先保留，原失败报告字节不变。远端输入d2a06c87b42b0cb497f3aca63e87237083c42861；合并b5a308bf3d3a0ef285317543c9783bb03ad2ab57；P0检查点9658216940e516d80bb280f69a066b7ca7446659已推送回读。P0 A–G PASS，协议冻结标记已绑定未改正文。P1 D/D+S/W完整机制、六Fit身份及初始化、训练/恢复/评价/诊断/绘图接口完成；合成机制、梯度、因果边界、原子恢复及三臂各100步Batch32 Benchmark完成。完整验收与范围见13_reports/wp17_cpa_v1/P1_20261128/ENGINEERING_ACCEPTANCE_REPORT.md，最终发布核验见同目录RELEASE_VERIFICATION.json；命令见RUN_COMMANDS.md；源码07_src/wp17_cpa_v1，配置08_configs/wp17_cpa_v1，测试09_tests/wp17_cpa_v1，合成图与清单12_figures/wp17_cpa_v1/SYNTHETIC。最终Output Commit以Git回执为准。

状态ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。六Fit纯训练合成估算约4.95小时，验证/Probe/保存/绘图另计，建议预留8小时；峰值分配显存约293MiB。正式Fit启动仍仅限研究者本人；Codex未执行formal或resume命令。真实Train/Val模型forward/backward/Optimizer.step=0；Final Test持续SEALED、载荷读取=0。未生成正式预测曲线。历史WP16及早期同步阻断状态不覆盖本段当前事实。