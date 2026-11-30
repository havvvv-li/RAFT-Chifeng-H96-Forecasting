# RAFT 历史相似检索证据图件工作包归档

- 日期：2026-11-30
- 角色：ChatGPT 科研分析与工作包制定
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130
- 输入 main HEAD：0c95087be7f7f5c1593bf525af29d7fc44f82f8b
- 工作包归档 Commit：b530af1cf0a23f77848aec42b75647e6fe16b720
- 项目：RAFT-Chifeng-H96；与 PRDFA-CfN/CPADS 分离

## 1. 本轮目标与恢复结论

本轮先按用户指定入口恢复私人仓库的实际科研上下文，再确定历史相似检索机制图件能否不依赖 WP17-R1 先行制作。

已读取并核对 AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md、PROJECT_BINDINGS.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md，以及 WP10/WP14/WP15-A 的历史结果与对应协议/回执。

确认 GitHub 私人连接器在本会话可读写；此前声称连接器不可用是错误判断。main 写前 HEAD 为 0c95087be7f7f5c1593bf525af29d7fc44f82f8b。读取与归档均针对 RAFT-Chifeng-H96，不将其他项目的 CPADS 状态合并进来。

## 2. 历史证据核验

### WP10
- RETRIEVAL_CASES.csv 共 17,040 条候选记录，包含 mode/domain/date/period/rank 与 Key/Value 起止时间。
- Uni-PV / Cold-Val / 2022-11-28 / period=1 的 Top-20 共 20 条。
- 以原始 rank 顺序按 Key 区间贪心去重，得到 5 个非重叠候选，原始 rank 为 1、4、5、9、18。
- period=1/2/4 的代表历史时间窗基本一致，少数 rank 位置略有变化；主图固定 period=1。
- RETRIEVAL_VALUE_TRACKING.csv 的 Multi/Cold-Val/period=1 有 2022-11-28、29、30 三天 × Wind/PV/Load 共 9 条目标级记录，可用于比较共享 Key 排序下的 Value 迁移差异。

### WP14 Layer A
- LAYER_A_RUN_RECEIPT：Train 候选 24,433；Ordinary Val 68 日；Cold-Val 3 日、1 个连续事件；Top-K 118,164 行；指标 19,441 行；支持度 13,089 行。
- 回执确认 optimizer_steps=0、backward_calls=0、formally_fitted_models=0、final_test_access=0。
- 预注册文件确认 NC1=Random retrieval，NC2=Key-Value mismatch。
- Cold-Val K=20 聚合行：D4 相对 D0 的 Wind RMSE 下降约 55.6%、PV RMSE 下降约 23.3%；Load 无 D4 归档行，不能补造。
- WP14 RETRIEVAL_VALUE_METRICS.csv 的 D0/D4/NC1/NC2 Cold-Val 检索视角指标为 K=20；不得从该文件伪造 K=1/5/10 的 Value 指标。
- D4 对 Wind/PV 有检索-only 正向证据，不足以证明端到端模型已有稳定检索增强收益。WP14 B0/B1/B2 Cold nMSE 均值 0.20989/0.21456/0.22357，B0 无检索仍最好。

### WP15-A
Cold-Val NEIGHBOR_SUPPORT_SUMMARY：
- B1 的 Wind/PV/Load 冷候选权重均为 0。
- B2-PV 冷候选权重约 0.672、不同历史日期 7、Value shape_corr 约 0.980。
- B2-Wind 冷候选权重约 0.284，但日期约 1.67、phase_error 约 16.12 steps、shape_corr 约 0.048。
- B2-Load 与 B1 相同。
- B2 同时改变功率打分与权重几何，不得把差异归因于某一个单独因素。

## 3. 科研判断与本轮决策

1. 历史 WP10/WP14/WP15-A 已有检索证据，当前四张摘要图可以直接制作，不必等待 WP17-R1。
2. WP15-B 与 WP17-CPA 的近期冷过程实验没有使用相似检索；其预测结果不能被称为 RAFT 检索增强结果。
3. 四张图定位为历史检索机制证据：候选时间足迹、检索-only 对照、低温候选支持度、Top-K Value 一致性/分歧。
4. HRET-F01 使用元数据绘制 Key/Value 时间窗，不得把候选时间窗误画为真实功率曲线。
5. 完整 Query/Top-K Key/Value 原始曲线需要另做本机数据资产核验。WP14 RETRIEVAL_TOPK_CASES.csv 的 LFS 指针已核验，指向约 222,565,746 bytes 对象；本会话未能核验本机 LFS 缓存，不能声称已取得原始数组。
6. Codex workspace_info 工具调用返回内部错误，本会话不能观察 Codex 本地工作区或本机执行进程状态。此限制不影响 GitHub 读写和工作包归档；本轮不声称已执行本机绘图。

## 4. 新增工作包与路径

已提交：
- 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/START_HERE.md
- 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/FIGURE_SPEC_V1.0.md
- 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/DATA_SOURCE_BINDINGS.csv
- 06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/CODEX_EXECUTION_PROMPT.md

数据源 SHA256 绑定已记录，包含 WP10 RETRIEVAL_CASES / RETRIEVAL_VALUE_TRACKING、WP14 RETRIEVAL_VIEW_RESULTS / RETRIEVAL_NEGATIVE_CONTROLS / RETRIEVAL_VALUE_METRICS、WP15-A NEIGHBOR_SUPPORT_SUMMARY，以及 WP14 Top-K LFS 对象指针。

## 5. 执行边界与状态

本轮只做仓库读取、证据筛选、数值复核、科研方案与 Codex 工作包归档。
- 新 Fit：0
- 模型训练 / backward / optimizer update：0
- 新模型 forward：0
- 新检索 / Top-K 重算：0
- Final Test 访问：0；SEALED
- 四张真实图：尚未绘制，FIGURES_PENDING
- Codex 本地执行状态：UNKNOWN（workspace 工具内部失败，未观察本机）

WP17-R1 V1.0.1 原有 P0–P3 诊断授权保持独立，不是四张历史图的前置条件。本工作包不自动启动 WP17-R1。

## 6. 下一步

Codex 按本工作包执行四张真实图、独立绘图脚本、合成验收、图件清单、回执、审阅报告和原始轨迹资产审计；提交 main 并提供远端 SHA。随后 ChatGPT 独立审阅真实图件及结论，再决定是否进入完整 Query—Top-K 原始曲线的单独绘制任务。


## 7. GitHub 远端归档验收补记

- 工作包文件、逐轮日志、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、RESEARCH_RESUME_PROMPT 与 12_figures/README.md 均已写入 main。
- 状态/索引更新后、此补记前核验的 main 最新 Commit：a56aa8fd7e31a8bc3e8a8220fc3a553f349a11c9。
- 工作包 4 个文件、科研日志和 5 个入口/状态文件均已通过 GitHub 远端回读；对应路径存在且内容非空。
- DATA_SOURCE_BINDINGS.csv 的 7 条源文件 SHA256 与 HISTORICAL_EVIDENCE_INDEX.csv 逐条一致（7/7）。
- 远端最终图件尚未产生；HRET-F01–F04 仍为 FIGURES_PENDING。Codex 本地运行状态未知。
