# RAFT H96预测曲线候选审计工作包归档

- 日期：2026-11-30
- Task ID：RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
- 角色：ChatGPT科研方案修订、仓库协议核验、Codex任务书
- 输入main HEAD：f146b9bb52d94adb1236b3398688cf544be7365a

## 本轮问题

研究者指出上一轮未完整归档“先做预测曲线候选审计，再一次性完成最终六图/七图”的设计，并询问是否应提供Codex明确指令。重新核验main后确认：上一轮仅归档了审计先行的决策建议，没有提交本次完整的优先级、候选表交付、候选选择和Codex执行任务书。

## 本轮仓库事实核验

- 当前仓库main HEAD为f146b9bb52d94adb1236b3398688cf544be7365a，GitHub读写权限正常。
- WP15-B V1.2协议明确E0–E4均不调用检索、不建立Key-Value库/缓存；10个正式开发预测NPZ可作为无检索预测来源，但不能标为检索组。
- WP10输出审计记录L720_PREDICTION_OUTPUTS.csv（122,688行，12模型、71天、H96），并记录MULTISCALE_BRANCH_OUTPUTS.npz与LOCAL_FORECAST_OUTPUTS.npz。其局部分支是否能作为无检索反事实，必须结合源码和输出合同核验。
- WP15-A报告含B0无检索基线与B1/B2检索模型臂，且有同Seed/槽/域/目标配对汇总；但GitHub已归档文件是否包含可直接绘制的逐点最终预测，仍需Codex核验本机资产。没有数组不得新增Forward。
- WP14-FIT V1.1正式拟合未授权；WP17-CPA不使用检索。
- WP15-A Cold-Val B0/B1/B2聚合nMSE为0.20989/0.21456/0.22357，当前报告未显示检索组稳定整体增益。因此允许展示单日局部改善，但必须同时披露整体结果和反向日期。

## 本轮方案

创建只读候选审计工作包，按研究者优先级WP15-B→WP10，补查WP15-A，必要时核验WP17-CPA。输出CURVE_CANDIDATE_AUDIT.md、CURVE_CANDIDATE_TABLE.csv、Receipt及1–2组轻量候选预览。候选筛选优先Cold-Val、PV、同日期/同目标/同H96/同Seed/同真值和单位。严格区分严格配对、同Seed实验臂对照、跨实验说明性案例和组件级输出。

审计后由研究者选择1–2组，再决定最终六图/七图。若找到有效正向配对，建议F06加入实际值/无检索/有检索曲线、F07保留PV/Wind支持结构；若未找到则不强行宣称检索收益。

## 授权边界

本轮只创建工作包，不执行Codex审计。工作包禁止Fit、训练、Forward/Inference、新预测、检索重算、Top-K重排、Scaler拟合和Final Test访问。Final Test SEALED。Codex执行后应归档全部必要审计结果并等待研究者选图，不得自行进入最终绘图。

## 文件

- 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/START_HERE.md
- 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/AUDIT_PROTOCOL_V1.0.md
- 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CURVE_CANDIDATE_TABLE_SCHEMA.csv
- 06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/CODEX_EXECUTION_PROMPT.md
- 决策：05_decisions/2026-11-30_RAFT_CURVE_CANDIDATE_AUDIT_V1.0.md
