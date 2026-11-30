# RAFT预测曲线候选审计执行范围收敛决策 V1.0.1

- 日期：2026-11-30
- Task ID：RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
- Input main HEAD：c9357cd4e084b170986c696f284f34f31d37d4a4
- Status：EXECUTION_SCOPE_REFINED / READY_FOR_CODEX
- Related package：06_workpackages/retrospective_retrieval_figures/RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130/

## 决策

上一版Codex任务书范围偏宽，容易把核心任务扩展为全量科研资产审计，增加不必要的执行时间。本轮目标收敛为：从现有开发域预测输出中找到1–2组真实、身份清楚、可用于汇报展示的无检索/有检索预测曲线对比（实际值＋两组预测）。

当前执行顺序调整为：
1. WP15-A：优先检查B0无检索与B1/B2检索臂的现成逐点最终预测和共同真值；
2. WP10：仅在WP15-A缺少可绘制配对时，检查少量相关最终预测输出；
3. WP15-B：按需提供独立无检索参考曲线，不作为检索开关对照；
4. WP17-CPA默认跳过。

只检查最有希望的1–2组候选，不要求穷举全部日期/Seed、全量资产扫描、通用化审计脚本、合成测试或全面SHA清单。保留最小报告、候选表、最多两张预览和简短Receipt。只对入选源资产记录必要身份及SHA。

保留科研真实性边界：不能将WP15-B称为检索实验；不能把WP10组件输出误称为最终预测；不能把跨实验拼接称为严格配对；若单日改善而整体指标不改善，必须说明；无现成逐点输出就不重跑模型。Final Test继续SEALED。

本修订仅收敛Codex本轮工作量，不改变最终HRET六图/七图的后续决策。Codex完成候选审计后停止，等待研究者选图。
