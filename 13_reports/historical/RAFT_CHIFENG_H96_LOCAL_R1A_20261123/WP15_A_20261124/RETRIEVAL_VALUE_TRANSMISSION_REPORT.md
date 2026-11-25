# 候选 Value 到最终预测

CHECKPOINT_LAYER_TRACE.csv 逐批保存 raw→池化→Train 标准化→候选未来末端 Offset→Top20 加权→线性投影→3×softmax 融合→目标 decoder→输出形态、均值、方差、时间差分尺度及可定义的通道相关。缓存原生的 Offset 值与独立重算物理值后标准化对齐，SCALE_AND_OFFSET_DIAGNOSTIC.csv 最大 RMS 差 2.14e-07。独立重构输出重新通过逐点回放容差。

V0 直接用原始绝对联合 Value；V1 用实际池化末端中心化输出，额外把它以已知 Query 起报观测重锚、展开为物理参考。V1 这一重锚是诊断，实际模型混合的是投影后的中心化张量。V2 候选以自身已知起报点为锚，迁移到当前起报点；V3 积分原始一阶差分并用同一锚，未做新平滑时和 V2 数学等价。上述可比的物理参考见 RETRIEVAL_VALUE_TRAJECTORY_METRICS.csv；投影张量本身没有物理预测单位。

| 域 | 组 | 目标 | P1 原始 Value RMSE | 日内相关 | Ramp MAE |
|---|---|---|---|---|---|
| Ordinary Val | B1 | Wind | 817.631 | 0.172 | 39.936 |
| Ordinary Val | B1 | PV | 112.984 | 0.914 | 10.855 |
| Ordinary Val | B1 | Load | 279.093 | 0.285 | 24.052 |
| Ordinary Val | B2 | Wind | 662.785 | 0.268 | 39.110 |
| Ordinary Val | B2 | PV | 84.114 | 0.953 | 9.257 |
| Ordinary Val | B2 | Load | 279.093 | 0.285 | 24.052 |
| Cold-Val | B1 | Wind | 926.916 | 0.420 | 35.737 |
| Cold-Val | B1 | PV | 144.081 | 0.837 | 12.707 |
| Cold-Val | B1 | Load | 363.957 | 0.475 | 25.033 |
| Cold-Val | B2 | Wind | 411.229 | 0.807 | 31.725 |
| Cold-Val | B2 | PV | 110.451 | 0.913 | 7.652 |
| Cold-Val | B2 | Load | 363.957 | 0.475 | 25.033 |

移除尺度在投影后进行，保留原 alpha；联合 Value 保留三通道，单独屏蔽某个通道只能说明推理时的依赖和干扰。相同的 Load 检索缓存仍可产生不同预测，因为训练后的投影、公共编码器和 Load decoder 权重均可不同。

| 域 | 组 | 目标 | 关检索预测 ΔRMSE | 关检索误差 ΔnMSE | 随机检索 ΔnMSE | 匹配胜随机 Seed/3 | 天气×检索交互 ΔnMSE |
|---|---|---|---|---|---|---|---|
| Ordinary Val | B1 | Wind | 45.18 | 0.004 | 0.003 | 3 | -0.007 |
| Ordinary Val | B1 | PV | 25.64 | 0.017 | 0.020 | 3 | 0.008 |
| Ordinary Val | B1 | Load | 9.96 | -0.001 | -0.003 | 1 | -0.006 |
| Ordinary Val | B2 | Wind | 31.32 | 0.001 | 0.002 | 3 | -0.008 |
| Ordinary Val | B2 | PV | 128.07 | 0.327 | 0.355 | 3 | 0.143 |
| Ordinary Val | B2 | Load | 11.12 | -0.005 | -0.005 | 1 | -0.005 |
| Cold-Val | B1 | Wind | 55.01 | -0.012 | -0.012 | 0 | -0.048 |
| Cold-Val | B1 | PV | 22.43 | 0.046 | 0.051 | 3 | -0.040 |
| Cold-Val | B1 | Load | 17.97 | -0.000 | -0.002 | 0 | -0.045 |
| Cold-Val | B2 | Wind | 33.59 | -0.001 | -0.001 | 1 | -0.029 |
| Cold-Val | B2 | PV | 101.67 | 0.352 | 0.382 | 3 | 0.008 |
| Cold-Val | B2 | Load | 16.07 | -0.022 | -0.024 | 0 | -0.035 |
