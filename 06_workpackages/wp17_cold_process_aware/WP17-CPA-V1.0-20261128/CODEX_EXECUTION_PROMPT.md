# Codex执行指令｜WP17-CPA V1.0 P0＋P1工程准备

继续我的RAFT赤峰2022风光荷H96研究。唯一正式科研档案为私人GitHub仓库：
https://github.com/havvvv-li/RAFT-Chifeng-H96-Forecasting
默认分支main。

先同步并读取执行时最新main HEAD，保护本机未提交文件和正在运行的冻结目录；读取AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md、00_governance逐轮归档和科研图件规范。不得强推或覆盖他人工作。

当前唯一工作包：
06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/START_HERE.md

按以下顺序完整执行：
1. 先完整阅读RESEARCH_EXPERIMENT_PROTOCOL_V1.0_CANDIDATE.md、FIT_REGISTRY_V1.0.csv、P0_READONLY_AUDIT_TASKBOOK_V1.0.md、P1_ENGINEERING_TASKBOOK_V1.0.md、MECHANISM_EVIDENCE_AND_FIGURE_CONTRACT_V1.0.md。
2. 执行P0只读审计。P0任何关键项BLOCKED，立即停止P1受影响部分并报告证据，不得自行修改公式、时间索引、模型结构或Fit矩阵。
3. 只有P0所有A–G均PASS，才按原协议冻结并执行P1完整工程实现、合成测试和100–200步合成benchmark。
4. 研究内容一必须实现八维低温过程状态、全局15分钟时间对齐、480槽状态序列、三分支因果多尺度编码，输出Z[B,96,12]。
5. 研究内容二必须实现Train正值P90连续严重度、alpha=2、按32209×96训练窗口出现次数全局归一的逐时刻加权，只改变point normalized MSE。
6. 研究内容三必须实现233个多尺度历史Tokens、未来96 Query逐时刻Cross-Attention；D+S还必须同时实现低温状态条件Query和Wind/PV/Load目标专属FiLM。
7. 第一阶段新增Fit严格只有D/D+S/W各Seed42/3407共6项；E0复用WP15-B V1.2正式结果，不重训E0。不得增加/减少实验臂、Seed、Epoch、输入或损失，不得将复杂机制替换为简单拼接、池化、单尺度或末端残差。
8. P1只允许合成forward/backward与合成benchmark。禁止真实Train/Val模型forward、backward、Optimizer.step、预测、Checkpoint选择或正式Fit。禁止读取任何Final Test载荷。不得启动正式Runner。
9. P1通过后仅交付ENGINEERING_READY/HUMAN_RUN_REQUIRED、唯一人工PowerShell启动/状态/恢复命令和资源预算。正式6 Fit由研究者本人手动启动，Codex不得执行启动命令。
10. 所有新增源码、配置、测试、合成日志、资源报告、图件脚本/模板、SHA、Codex回执必须提交GitHub并远端回读；更新HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG及科研日志。

如工程资源不足，优化实现效率；若仍不能按协议实现，BLOCK并报告，不得静默简化。每一步返回真实路径、输入/输出Commit、测试和权限状态。Final Test始终SEALED。
