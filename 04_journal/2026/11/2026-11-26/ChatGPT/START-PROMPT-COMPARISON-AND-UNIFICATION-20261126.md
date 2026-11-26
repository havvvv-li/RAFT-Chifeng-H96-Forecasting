# 2026-11-26 | ChatGPT | START-PROMPT-COMPARISON-AND-UNIFICATION

- Task ID: CHATGPT-START-PROMPT-COMPARISON-20261126
- Repository: havvvv-li/RAFT-Chifeng-H96-Forecasting
- Branch: main
- Input Commit: 2bd5485ef54c94819d4c185cdac334b4047e8487
- Status: REPOSITORY_REVIEWED / PROMPT_COMPARISON_COMPLETED / UNIFIED_PROMPT_ARCHIVED

## 1. 研究者问题

研究者比较其简明新窗口启动指令与上一轮ChatGPT提供的长篇交接指令，询问哪版更准确，并再次强调每轮科研回复都必须归档。

## 2. 本轮实际核验

已核验本轮开始时远端main HEAD为 2bd5485ef54c94819d4c185cdac334b4047e8487。读取：
- AGENTS.md
- HANDOFF.md
- RESEARCH_STATUS.md
- RESEARCH_RESUME_PROMPT.md
- TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md
- RESEARCH_COLLABORATION_PROTOCOL_V1.0.md
- SCIENTIFIC_FIGURE_POLICY_V1.0.md
- REPOSITORY_DIRECTORY_POLICY.md
- CURRENT_RUN_STATUS.md
- PROJECT_BINDINGS.md
- CHANGELOG.md
- 既有 CHATGPT_NEW_WINDOW_HANDOFF_20261126.md

正式制度明确：每轮正常科研回复都要归档；即使短答也需简短日志；无科研内容确认轮也要记确认事项、影响及无变更状态。结束时核对HEAD、提交本轮新文件、凝练日志、更新HANDOFF和必要状态、远端回读，不强推。

## 3. 判断

研究者提供的简明指令更适合作为新ChatGPT窗口的主启动指令：它以读取最新仓库事实为中心，避免长篇静态摘要随时间过期；其逐轮归档、Git提交回读、Codex工作包、绘图、授权边界均与正式治理制度一致。

上一轮长篇指令更适合作为项目背景和阶段事实的补充交接文件，而不宜代替主启动指令。其价值在于明确当前研究主线、WP15-B V1.2结果、V3.1边界、下一步曲线诊断和资产权限；缺点是篇幅较长、静态事实可能过时，且对话展示的WritingBlock中有一处历史Input HEAD末尾字符手误。GitHub已提交的背景交接文件中该HEAD锚点是正确的，但所有新窗口仍应重新读取实际HEAD，不应依赖硬编码SHA。

## 4. 本轮发现的状态一致性问题

- PROJECT_BINDINGS.md仍含WP15-B 20 Epoch及0/10初始化时点的旧快照；
- CURRENT_RUN_STATUS.md顶部仍记录早期0/10初始化核验，但后续追加的WP15-B结果归档记录已说明10/10完成；
- RESEARCH_STATUS.md和HANDOFF.md后续条目已记录10/10、200 Epoch及E0正式选择。

这些旧条目应作为有时间戳的历史记录保留。新窗口应基于日期、Commit、正式结果报告和机器回执完成状态判读；后续可另建元数据同步任务，不在本轮静默覆盖旧记录。

## 5. 统一方案

新增主启动指令：
01_background/CHATGPT_NEW_WINDOW_START_PROMPT_V1.1_20261126.md

该指令采用研究者的简明结构，并补充：
- PROJECT_BINDINGS、CURRENT_RUN_STATUS、RESEARCH_COLLABORATION_PROTOCOL、REPOSITORY_DIRECTORY_POLICY、决策台账、历史索引和专项交接文件；
- 对旧状态快照与最新正式结果的时间顺序核验要求；
- 每轮日志、HANDOFF、必要状态更新、远端提交与回读的完整闭环；
- 不得假设旧窗口未提交内容自动恢复；
- 当前有效数据权限、Final Test及未经批准实验的边界。

详细研究事实仍由 CHATGPT_NEW_WINDOW_HANDOFF_20261126.md 承载；主启动指令负责指导新窗口先读取仓库并恢复真实状态。

## 6. 研究授权与结论边界

本轮只进行仓库规则核验和启动指令整合。未修改WP15-B正式协议、模型、数据划分、实验结果、访问登记或授权。无新增Fit/推理/Test访问授权；Final Test SEALED。曲线诊断仍为建议/待研究者批准。
