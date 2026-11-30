# GitHub连接恢复与HRET预测曲线候选审计顺序讨论

- 日期：2026-11-30
- Task ID：GITHUB-CONNECTIVITY-AND-HRET-CURVE-AUDIT-20261130
- 角色：ChatGPT科研接续、仓库读取与逐轮归档
- 输入 main HEAD：906dbd2dd2b52db70de8c16a59ea0c04f9598ed7

## 1. GitHub连接状态

重新使用已授权的havvvv-li个人GitHub连接读取私人仓库 havvvv-li/RAFT-Chifeng-H96-Forecasting。get_repo返回仓库存在、默认分支main，权限admin/maintain/pull/push/triage均为true。成功读取main分支和AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、RESEARCH_RESUME_PROMPT.md、PROJECT_BINDINGS.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md、CURRENT_RUN_STATUS.md及HRET V1.1.0工作包文件。

实际输入HEAD：906dbd2dd2b52db70de8c16a59ea0c04f9598ed7。此前“当前会话没有GitHub连接器”的判断已纠正：当前会话具备仓库读写权限。按本轮写前核验，HEAD与输入基线一致。

## 2. 接续上下文与问题

当前项目为RAFT-Chifeng-H96，不与PRDFA-CfN混淆。HRET V1.1.0六图重设计工作包已归档，尚未执行。研究者进一步指出，预测曲线可能存在于其他实验包，不应只局限于WP10/WP14，也不应在未检查仓库前断言没有有检索/无检索预测对比。

## 3. 本轮科研判断

修正此前过窄的表述：当前HRET图件所绑定的数据不包含端到端检索增强模型配对预测曲线，但这不代表整个RAFT仓库没有此类预测输出。需要先进行跨实验的只读候选审计，再决定最终六/七图方案。

审计应覆盖WP10、WP14、WP15-A、WP15-B、WP17-CPA等已归档工作包，核验真实预测/真值、检索开关、任务身份、目标、日期、H96起报/时间轴、Seed、Checkpoint、Scaler及指标。WP15-B/WP17-CPA已知未使用相似检索，不可作为有检索曲线。WP14-FIT V1.1正式拟合未获授权。WP10检索Value离线证据不能冒充模型预测。WP15-A需按真实冻结协议和资产核验。

若找到严格配对的有检索/无检索结果，建议绘制真实值+无检索预测+有检索预测时序曲线，必要时加局部放大与残差面板。可优先展示清晰PV Cold-Val案例，但完整注册日期/Seed、反向结果及其他目标仍应在Manifest/汇总中保留。跨实验或不同Seed的非配对结果只能作为明确标注的独立案例，不能声称检索单因素造成改善。

## 4. 版本状态

HRET V1.1.0保留为已归档的六图视觉设计候选，不覆盖历史版本；在预测曲线候选审计完成前，不建议直接发出其最终绘图执行指令。后续依据审计证据决定六图或七图、是否将预测曲线设为F06/F07，以及F05历史Value轨迹和F06 PV/Wind结构对照的取舍。

## 5. 授权边界与未完成事项

本轮仅读取仓库并归档决策；未执行候选预测文件审计，未生成或修改图件，未运行Codex，未进行Fit、训练、模型Forward、检索重算、Top-K重排。Final Test访问=0，SEALED。

下一步建议：先形成只读“预测曲线候选资产审计”工作包，待研究者确认后由Codex执行；审计结束后再冻结最终六/七图绘图工作包。
