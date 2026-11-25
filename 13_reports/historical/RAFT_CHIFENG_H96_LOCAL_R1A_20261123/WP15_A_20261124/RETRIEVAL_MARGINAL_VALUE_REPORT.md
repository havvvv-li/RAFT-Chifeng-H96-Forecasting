# 相对 B0 的检索边际价值

令 e=Y−B0、d=R−B0。每组以同一 Seed、同槽、同域、同目标的 B0 和候选物理 Value 配对。固定 lambda 的误差改善量为 2λ·mean(e d)−λ²·mean(d²)，正值为改善。常数映射为 0/.25/.5/.75/1；不按 Cold 定正式权重。事后边界最优值用 clip(mean(e d)/mean(d²),0,1)，已经读取目标真值，仅为描述性上界。RETRIEVAL_MARGIN.csv 有原始、去均值和 Ramp 三空间逐日及域汇总；下表仅列 P1 的 C 槽物理域种子均值。

| 域 | 候选 | P | 目标 | 固定 0.25 增益 MSE | oracle λ | oracle 增益 MSE |
|---|---|---|---|---|---|---|
| Cold-Val | B1 | 1 | Load | -9890.4 | 0.000 | 0.0 |
| Cold-Val | B1 | 1 | PV | -492.5 | 0.056 | 73.6 |
| Cold-Val | B1 | 1 | Wind | -48828.8 | 0.016 | 333.2 |
| Cold-Val | B2 | 1 | Load | -9890.4 | 0.000 | 0.0 |
| Cold-Val | B2 | 1 | PV | -127.4 | 0.113 | 70.8 |
| Cold-Val | B2 | 1 | Wind | -3306.3 | 0.072 | 897.0 |
| Cold-Val | lag96 | 1 | Load | -24288.7 | 0.000 | 0.0 |
| Cold-Val | lag96 | 1 | PV | -522.6 | 0.051 | 37.0 |
| Cold-Val | lag96 | 1 | Wind | -171349.8 | 0.000 | 0.0 |
| Cold-Val | legal_uniform_control | 1 | Load | -18140.8 | 0.000 | 0.0 |
| Cold-Val | legal_uniform_control | 1 | PV | -3506.4 | 0.007 | 4.3 |
| Cold-Val | legal_uniform_control | 1 | Wind | -94024.5 | 0.012 | 433.6 |
| Ordinary Val | B1 | 1 | Load | -2566.9 | 0.044 | 179.6 |
| Ordinary Val | B1 | 1 | PV | -523.1 | 0.006 | 0.6 |
| Ordinary Val | B1 | 1 | Wind | -2955.2 | 0.116 | 9913.4 |
| Ordinary Val | B2 | 1 | Load | -2566.9 | 0.044 | 179.6 |
| Ordinary Val | B2 | 1 | PV | -127.6 | 0.046 | 10.0 |
| Ordinary Val | B2 | 1 | Wind | 2655.1 | 0.134 | 8652.6 |
| Ordinary Val | lag96 | 1 | Load | -4546.1 | 0.008 | 8.4 |
| Ordinary Val | lag96 | 1 | PV | -193.3 | 0.081 | 61.5 |
| Ordinary Val | lag96 | 1 | Wind | -25873.2 | 0.066 | 4427.7 |
| Ordinary Val | legal_uniform_control | 1 | Load | -4962.6 | 0.020 | 78.1 |
| Ordinary Val | legal_uniform_control | 1 | PV | -3138.4 | 0.017 | 21.9 |
| Ordinary Val | legal_uniform_control | 1 | Wind | -3393.2 | 0.109 | 9152.1 |

VALUE_GAIN_SUPPORT_ASSOCIATIONS.csv 将固定 lambda 增益与可在检索时计算的候选重叠、相位、天气/功率等级等相关联；仅保留描述统计。Cold 每尺度仅三天同一事件，无法拟合可靠性规则。真实未来目标参与的 B0 误差、候选相对真值 Ramp 误差及候选相对真值的尺度相关分歧仅用于事后诊断。可用于起报的代理单列。现有 WP12/WP14 目录文件名与 V1.1.2 发行、结果回执内未发现逐训练窗口的严格 OOF 残差资产。训练内残差可得性不等于 OOF 合法性。
