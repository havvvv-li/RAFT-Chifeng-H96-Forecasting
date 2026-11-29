# Codex一次性执行指令｜WP17-R1 V1.0.1

唯一仓库：https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting  
Branch：main  
唯一工作包入口：06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0.1-20261129/START_HERE.md  
设计输入Commit：95a0af924d7d25be8a86fb387c3e382dc657418e

你负责授权后的本地工程诊断、真实数据只读计算、脚本/测试、结果和科研图件归档。ChatGPT负责科研审查和结果独立复算；研究者负责实验和数据权限。先读AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL、SCIENTIFIC_FIGURE_POLICY及本工作包全部文件。

## 0. 执行门禁

读取EXECUTION_AUTHORIZATION_V1.0.1.json。本轮研究者批准方法修订、文件统一和执行准备，不等于批准真实Checkpoint前向或真实数据检索。当前codex_execution、source_asset_binding_audit、real_checkpoint_forward、fixed_checkpoint_path_interventions、fixed_checkpoint_train_only_probe、train_only_retrieval_support_audit、query_future_value_evaluation_after_rank_lock均NOT_AUTHORIZED。

只要相应阶段未获明确授权：不加载NPZ/PT、不运行模型/Probe/检索、不处理真实开发数据、不修改授权文件；返回WAITING_RESEARCHER_EXECUTION_AUTHORIZATION。Codex不得自行修改授权文件。

## 1. 获批后一次性执行

研究者更新授权后，在同一个Codex任务中按P0→P1→P2→P3完成全部已授权阶段，不拆成多轮小确认，不重复询问协议已明确的事项。只在真实身份不一致、数据边界无法证明、Checkpoint复现失败或防泄漏失败时阻断相关分支。

P0关键数据/源码身份失败：停止依赖计算。P1 Checkpoint复现失败：停止对应Seed/slot的路径干预和Probe；若P0数据/源码身份通过，P2的D0-D6与D7-WP14可继续，D7-WP17等待状态尺度绑定。P2防泄漏失败：不允许Value评价。任何Test访问企图立即终止。

## 2. P0只读绑定审计

核对main HEAD、工作区、活动进程和锁；PHYS_V31_DEVELOPMENT.npz SHA/形状/时间边界；D+S两Seed C/V Checkpoint、COMPLETE、RUN_MANIFEST、MECHANISM_EVIDENCE、预测NPZ；E0/D/W比较资产；P0_SOURCE_IDENTITIES.json内27项冻结依赖在D:/codex code/...的存在性和SHA；WP17源码、WP14 retrieval.py、WP12 assets.py及V3.1派生源码身份；Python/PyTorch/CUDA/GPU；天气8通道语义、单位、原生1h/四槽复制；D+S C/V两个Seed的ColdEncoder mean/sd与Train-only fit_statistics一致性；Probe唯一时间索引和32209候选窗口。不得打开年度母本，不读取/哈希/扫描Final Test。

## 3. P1固定Checkpoint诊断

严格按CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.1.md：
1. D+S两Seed C/V复现七日Val，归一化空间atol=1e-5、rtol=1e-5。
2. 外部Hook执行BASE/Q_OFF/FILM_OFF/QF_OFF和6h块错位；不得修改cpa.py；严格关闭投影输出。
3. 固定Probe：32304唯一Train时刻；T*、S_t、Z_t、S_t+Z_t四组输入；24个历史温度轨迹描述量；5折连续阻断、384槽embargo、fold内标准化、Ridge alpha=1.0；关键增量S_t+Z_t相对S_t。
4. 复核233 tokens真实滞后、per-token enrichment、熵和路径依赖。
5. 复算Bias²/CenteredMSE、Ramp、幅值/峰谷，形成12月14日Load根因证据链。

## 4. P2 Train-only检索

严格按TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.1.md：
1. 32209个Train stride=1窗口，Key720/Value96；建立TRAIN_AVAILABLE与HISTORY_DISJOINT两池。
2. 七个Val Query；Oracle weather只作离线条件；未来真实功率不进入检索API。
3. 执行D0-D6；D7-WP17按480×8标准化对齐状态序列负均方距离；D7-WP14复用原20维WP14摘要。两个D7分别作为D6扩展，不可叠加。
4. Query内百分位秩归一、等权融合；K={1,5,10,20}。Top-K Value主结果等权均值，不搜索tau、不在Val调权。
5. 分块计算D7-WP17，不物化全量32209×480×8数组。
6. 输出Top-K和RETRIEVAL_QUERY_LOCK.json及SHA；完成未来真值扰动不变测试后才允许独立读取Val未来真值评价Value。
7. 执行Random和固定循环错配负对照，评价12月14日Load下降/谷值支持。

## 5. P3独立复算、图件和归档

所有指标可由逐点输出、候选表和脚本独立复算。生成FIGURE_CONTRACT指定真实图；绘图与计算分离，合成图不得冒充真实结果。运行TEST_MATRIX；写R1_REPORT.md、RAFT_REENTRY_DECISION.md、FIGURE_MANIFEST.csv、SHA256_MANIFEST.txt、CODEX_RECEIPT.json。

只写10_experiments/WP17-R1/V1.0.1/SPLIT_V3.1/、07_src/wp17_r1_diagnostic_v1_0_1/、09_tests/wp17_r1_diagnostic_v1_0_1/、12_figures/wp17_r1_diagnostic/V1.0.1/。不修改WP17 V1.0六Fit、Checkpoint、Release、源码、配置、Split或历史结果。更新04_journal、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG；新文件提交main并远端回读核验。

## 6. 永久禁止项

新Fit=0；训练=0；backward=0；Optimizer.step=0；梯度更新=0；Checkpoint重选=0；模型组合=0；WP17 V1.0冻结资产改动=0；Final Test payload reads=0。

最终回执必须包含Task ID、Input/Output Commit、branch、本机工作目录、资产/源码SHA、环境、P0/P1/P2/P3状态、Checkpoint复现误差、Probe折和样本数、D7版本与评分、泄漏测试、测试矩阵、图件状态、Fit=0、optimizer_updates=0、Test payload reads=0、未完成项及原因。