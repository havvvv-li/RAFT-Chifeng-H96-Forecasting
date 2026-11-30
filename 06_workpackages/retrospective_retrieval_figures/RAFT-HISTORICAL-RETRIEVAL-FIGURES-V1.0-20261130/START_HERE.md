# RAFT 历史相似检索证据图件工作包 V1.0

- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130
- Input main HEAD：0c95087be7f7f5c1593bf525af29d7fc44f82f8b
- Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）
- Branch：main
- Status：WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / FIGURES_PENDING
- Project：RAFT-Chifeng-H96 极端低温风光荷 H96 预测

## 1. 本工作包目的

直接使用已经归档的 WP10、WP14 Layer A、WP15-A 历史真实检索诊断结果，制作四张历史检索机制证据图。无需等待 WP17-R1，也不启动训练、模型推理或重新检索。

四张图分别回答：
1. RAFT 在 2022-11-28 的 Uni-PV Query 实际检索了哪些历史 Key/Value 时间窗？Top-20 中有多少个真正不同的历史片段？
2. D4、D0、随机检索和 Key-Value 错配对照的检索-only Value 质量有什么差异？
3. B1/B2 对风光荷低温历史候选的支持度、日期多样性和 Value 形状一致性如何？
4. Top-K 候选 Value 的未来相关性、候选间分歧，以及 Key 相似分数与 Value 迁移质量之间是什么关系？

## 2. 工作包文件

- FIGURE_SPEC_V1.0.md：四张图的筛选条件、统计口径、预期结果和视觉设计。
- DATA_SOURCE_BINDINGS.csv：每份历史结果文件的正式仓库路径及 SHA256。
- CODEX_EXECUTION_PROMPT.md：可直接交给 Codex 的完整执行指令。

## 3. 已核验的核心事实

- WP10 RETRIEVAL_CASES.csv 共 17,040 条候选记录。Uni-PV / Cold-Val / 2022-11-28 / period=1 的 Top-20 可按 Key 时间窗贪心去重为 5 个非重叠代表候选，原始 rank 为 1、4、5、9、18。
- period=1/2/4 的五个代表历史时间窗基本一致，仅少数 rank 位置变化。主图固定使用 period=1，避免把三个高度相近视图重复当成独立案例。
- WP14 Layer A 回执：24,433 个 Train 候选、68 个 Ordinary Val 日、3 个 Cold-Val 日（一个连续寒潮过程）、118,164 条 Top-K 记录、19,441 条指标记录、13,089 条支持度记录；正式 Fit、backward、optimizer update、Final Test access 均为 0。
- WP14 负对照已由预注册文件确认：NC1=Random retrieval；NC2=Key-Value mismatch。
- WP15-A B1/B2 的冷候选支持证据已经归档；B2 对 PV 支持改善明显，但不能将 B2-Wind 或 B2-Load 解释成同等改善。
- WP10、WP14、WP15-A 的数据足以制作四张摘要图。完整 Query/Top-K 原始功率曲线仍需单独核验本机 NPZ/LFS 资产。

## 4. 授权边界

本工作包只授权读取已归档的历史开发域 CSV/JSON，并进行确定性统计、复算和绘图。

明确禁止：
- 新 Fit、神经网络训练、backward、optimizer update、参数更新；
- 新模型 forward、重新执行检索、重新计算 Top-K；
- 更改数据划分、历史候选池、检索协议、Checkpoint 或正式指标口径；
- 读取 Final Test 数据或载荷；
- 将历史检索-only Value 结果表述为已经实现稳定端到端 RAFT 检索增强预测收益；
- 将合成数据测试图作为真实科研图件。

Final Test 继续 SEALED。WP17-R1 V1.0.1 原有 P0–P3 授权独立有效，但本绘图工作不依赖它，也不得顺带启动它。

## 5. 输出位置与状态

预期输出：
- 绘图脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/
- 真实图件：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/
- 执行回执与资产审计：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/
- 研究报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/

本工作包提交不代表图件已完成。所有真实图件在 Codex 实际运行、独立核验和远端提交前均为 FIGURES_PENDING。
