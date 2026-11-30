# HRET V1.2.0八图集成绘图工作包创建日志

- 日期：2026-12-01
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.2.0-20261201
- 输入main HEAD：32a0e64d8a63a44364963990da0a6c218488801d

本轮重新读取V1.1.0 START_HERE、FIGURE_SPEC、DATA_SOURCE_BINDINGS、验收合同、Codex执行指令，以及八图整合审阅、WP15-A曲线候选审计和多日展示策略。正式创建独立V1.2.0工作包。

F01–F06完整继承V1.1.0原始定义；F07使用WP15-A Cold-Val三天96点/日的真实值+B0/B2预测，优先Seed0/C槽；B0 C epoch18、B2 C epoch6，属于不同训练臂各自Checkpoint。已有SELECTED_CURVES.csv仅含11-28和11-30两日，不能代替三日NPZ。F08仅从WP15-A已归档Ordinary-Val逐点输出中寻找连续5–7天窗口；没有则N/A，不新增Forward。

工作包文件：START_HERE.md、FIGURE_SPEC_V1.2.0.md、DATA_SOURCE_BINDINGS_V1.2.0.csv、FIGURE_SELECTION_AND_ACCEPTANCE_CONTRACT_V1.2.0.md、CODEX_EXECUTION_PROMPT.md。执行指令按研究者要求收敛为绘图核心任务，不要求全仓库大审计、复杂测试框架或无关资产清理。

当前状态：工作包创建并归档；Codex执行指令已准备，图件尚未绘制，EXECUTION_PENDING。无训练、Forward、新预测、检索重算或Final Test访问；Final Test SEALED。
