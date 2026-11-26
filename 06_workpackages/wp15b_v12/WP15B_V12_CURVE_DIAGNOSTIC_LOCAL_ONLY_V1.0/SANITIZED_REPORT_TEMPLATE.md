# WP15-B V1.2 脱敏曲线诊断汇总报告

- Task ID: WP15B-V12-CURVE-DIAGNOSTIC-LOCAL-ONLY-V1.0
- Input Commit:
- Diagnostic script/version:
- Reviewed figures: __ / 10
- PDF pages inspected:
- Source SHA checks: __ / 10
- Fit/inference/Test access: 0 / 0 / 0

## 1. 审阅覆盖
仅汇总 E0–E4 × Seed42/3407，C槽、Cold-Val、raw、all。报告不得含逐日真实值、预测值、原始曲线、图像、截图、PDF页内容或本机绝对路径。

## 2. 三目标汇总模式

| Target | Level bias | Amplitude | Phase | Ramp/dynamics | Seed consistency | E1–E4 vs same-seed E0 |
|---|---|---|---|---|---|---|
| Wind | | | | | | |
| PV | | | | | | |
| Load | | | | | | |

只填写跨日期/Seed聚合后的方向性类别和计数，不填写点值、日期级曲线摘要或可逆序列。

## 3. 模式频次
| Pattern | Wind | PV | Load | Evidence count | Uncertain count |
|---|---:|---:|---:|---:|---:|
| Level bias | | | | | |
| Amplitude shrinkage/overshoot | | | | | |
| Peak/valley phase shift | | | | | |
| Ramp smoothing/overshoot | | | | | |
| Transition-period anomaly | | | | | |
| Seed disagreement | | | | | |

## 4. 研究解释
每条结论按“观察—支持证据—反证/限制—可信度”写。区分视觉观察、已有聚合指标和研究假设。不得把相关现象写成因果结论。

## 5. 不能回答的问题
明确说明未使用的逐点数组/Checkpoint、未读取Test、无Persistence对照、Cold-Val五日连续窗口不是独立事件样本。对无法从图上可靠识别的内容标记UNCERTAIN。

## 6. 下一步候选
只提出候选研究问题和所需验证证据，不批准、不启动新Fit/推理/实验。
