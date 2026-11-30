# HRET图件任务整合审阅与上一轮指令纠正记录

- 日期：2026-11-30
- 输入main HEAD：d0115a7c362c5eb5c73ea3b3fe24494c06f59716
- 本轮性质：档案复核、科研图件任务整合判断、归档；无Codex执行授权。

## 1. 纠正事项

上一轮给出的六图任务指令未提交GitHub，也未实际读取V1.1.0历史工作包。它把F05/F06重新定义为预测曲线，遗漏已归档的两张补充机制图。该指令不应直接发给Codex。

## 2. 已重新读取的历史依据

- V1.0.1精选验收合同、执行报告和四张真实图的审阅报告；
- V1.1.0 START_HERE、FIGURE_SPEC、DATA_SOURCE_BINDINGS、FIGURE_SELECTION_AND_ACCEPTANCE_CONTRACT、CODEX_EXECUTION_PROMPT；
- V1.1.0视觉重设计日志、V1.0.1精选审阅/决策；
- WP15-A曲线候选审计报告、候选表、逐点曲线CSV和Receipt；
- 多日预测曲线展示策略决策及日志。

## 3. 核心发现

V1.0.1四张图已完成。V1.1.0已经归档六张图的设计，但Codex执行状态仍为EXECUTION_PENDING。其F05是Top-20未来Value候选轨迹，F06是同日PV/Wind检索支持结构对照；二者不能被预测曲线替换。

因此新增的预测曲线应编号F07/F08：
- F07：WP15-A Cold-Val连续3天真实预测曲线，优先同Seed0 C槽B0/B2；Cold-Val三天必须完整保留。
- F08：WP15-A Ordinary-Val连续5–7天真实预测曲线，PV优先，只有已归档逐点预测存在时才绘制；不存在则N/A，不新增Forward。
允许精选不同Seed，但跨Seed是非配对代表性展示，图面可不显示Seed，后台必须记录完整身份。单条曲线内部不得切换Seed或拼接不连续日期。

## 4. 图件体系

建议保留V1.1.0 F01–F06原样设计，并新增F07/F08，形成“六张机制证据图＋两张预测表现图”的八图组合。WP10/WP14检索-only证据与WP15-A端到端预测必须分组说明，不混为同一实验或因果链。

## 5. 本轮状态

本轮仅审阅、纠错和归档，没有创建新的Codex任务书，也没有授权Codex执行。后续先形成正式集成版V1.2.0工作包，再执行一次性绘图。无训练、Fit、Forward、新预测、检索重算或Final Test访问；Final Test SEALED。
