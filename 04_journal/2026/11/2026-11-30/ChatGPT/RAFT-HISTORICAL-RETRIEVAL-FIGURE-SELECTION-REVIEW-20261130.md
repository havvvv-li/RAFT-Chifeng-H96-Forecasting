# RAFT 历史相似检索图件选择复核与 V1.0.1 修订建议

- 日期：2026-11-30
- 角色：ChatGPT 科研分析、结果复核与图件方案审阅
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130
- 输入 main HEAD：5cc4c07c65b7f4e656fd1b278af12987014a574a
- 项目：RAFT-Chifeng-H96（与 PRDFA-CfN/CPADS 分离）

## 1. 本轮目标

研究者尚未把原 HRET-F01–F04 指令发给 Codex，希望先讨论是否应该选择更有价值的正向案例、重点展示 D4-PV、避免展示高度重叠的 Top-K 历史样本，并判断当前工作包/图件规范/执行提示是否需要修订。

## 2. 仓库恢复与事实核验

已读取当前 main 实际 HEAD、AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md、PROJECT_BINDINGS.md、CURRENT_RUN_STATUS.md、逐轮归档协议、科研绘图政策、HRET V1.0 工作包及最新科研日志。当前 main HEAD 为 5cc4c07c65b7f4e656fd1b278af12987014a574a，最新提交仅补记了 HRET 工作包远端归档验收；没有 HRET 真实图件结果提交。HRET V1.0 仍为 WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / FIGURES_PENDING。

已重新核验 WP10/WP14/WP15-A 的归档源文件。对大文件通过 Git blob 读取并筛选真实行，未将 Git blob SHA 与源文件 SHA256 混用；正式源 SHA256 以 HISTORICAL_EVIDENCE_INDEX.csv 为准。

## 3. 核心分析

- D4 定义为目标专属 Power + 未来 Oracle Weather 的检索视角。
- D4-PV Cold-Val daylight 三日聚合 RMSE 由 D0 219.6475 降至 D4 179.4824（约 18.3%），MAE 下降约 18.9%，Ramp MAE 下降约 17.5%，日内相关/差分相关提高；Random 与 Key-Value mismatch 明显更差。
- D4-PV 的候选支持在三天分别覆盖 8/6/7 个参考日期，平均 footprint overlap 0.316/0.352/0.368，effective neighbors 约 20。
- D4-Wind 虽然聚合 RMSE 下降约 55.6%，但 intraday corr 约 0.048、diff corr 约 -0.055，候选日期只有 1/2/2 个、窗口重叠约 99.1%；不建议作为主正向机制图。
- D4-Load 无归档结果，不补造。
- WP15-A B2-PV 冷候选权重 0.6718、日期 7、shape corr 0.9796、phase error 1.57 steps；B1-PV cold weight=0。B2 同时改变功率打分与权重几何，不能归因于单因素；WP15-A 整体 B0 仍为正式最好选择。
- WP10 Multi 的共享 Key 相似度对同一 Query 的三个目标相同，但 Value future correlation 不同；PV 三天维持约 0.929–0.949，Wind 在 11-30 降至 -0.641，Load 为 0.302，适合解释 Key–Value 迁移差异。
- WP14 PV daylight 逐日 RMSE 并非每天改善：11-28 D4 更好，11-29/30 D4 更差；动态相关/Ramp 方向与 RMSE 不完全一致。因此必须保留逐日面板，不能只展示聚合改善。
- 对 WP10 Uni-PV 2022-11-28 Top-20，按完整候选足迹 [key_start, value_end) rank-first 贪心去重，仍得到 5 个候选，rank=1/4/5/9/18。该规则比只检查 Key 窗口更严格。

## 4. 图件修订建议

建议 HRET-F01 保留 WP10 时间足迹图，改为完整 Key+Value 足迹不重叠选择，并在原始 NPZ 本机核验通过时才追加真实 Query/Key/Value 曲线；缺失时不得伪造。

建议 HRET-F02 改为 D4-PV 有效白天主图，展示 D0/D4/NC1/NC2 的 RMSE、MAE、intraday corr、diff corr、Ramp MAE；Wind/Load 不强制放主图，但完整数据写入报告。

建议 HRET-F03 展示 WP14 D4-PV 三日候选多样性与窗口重叠，并以独立子面板展示 WP15-A B1/B2-PV 支持变化，明确两者不是同一实验臂。

建议 HRET-F04 展示 WP10 Multi 的 Value future correlation/dispersion/Key-score relation，PV 高亮、Wind/Load 低饱和度参照，并加入 WP14 PV daylight 逐日 D0/D4 指标。

## 5. 科研决策边界

本轮不修改 HRET V1.0 原件，不更改 WP10/WP14/WP15-A 正式实验协议，不改变数据划分、指标、候选池、Checkpoint 或 Final Test 权限。只提出版本化 V1.0.1 图件工作包修订建议，等待研究者确认后再签发新 Codex 执行提示。

本轮新 Fit=0；training/backward/optimizer update=0；model forward=0；retrieval/Top-K recomputation=0；Final Test access=0，SEALED。未向 Codex 发送绘图指令。Codex 本机运行状态未由本会话检查，不能从远端无新结果推断本机进程状态。

## 6. 新增归档

- 11_reviews/2026-11-30_RAFT_HISTORICAL_RETRIEVAL_FIGURE_SELECTION_REVIEW.md
- 05_decisions/2026-11-30_HRET_FIGURE_SELECTION_REVISION_PROPOSAL.md
- 04_journal/2026/11/2026-11-30/ChatGPT/RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130.md

更新入口：
- HANDOFF.md
- RESEARCH_STATUS.md
- RESEARCH_RESUME_PROMPT.md
- 00_governance/CURRENT_RUN_STATUS.md
