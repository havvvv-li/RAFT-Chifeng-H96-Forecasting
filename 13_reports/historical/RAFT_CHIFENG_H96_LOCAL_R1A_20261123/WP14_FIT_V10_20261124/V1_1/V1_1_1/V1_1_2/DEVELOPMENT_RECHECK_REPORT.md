# 冻结口径复核

Ordinary 68天 D0–D7、lag96 和冻结 WP11 O 对照重新计算。WP11 12 个 O 权重与原标准化参数保持冻结，改变 Query 和 Train Value 后重新计算检索和预测。真正的新 WP14 scaler 只用新目标 Train。归档旧输入重放用于交叉校验。

| 目标 | 冻结路由 | Ordinary RMSE |
|---|---|---:|
| Wind | D4 / K20 | 662.7854 |
| PV 白天 | D4 / K20 | 125.3818 |
| Load | D0 / K20 | 279.0929 |

Cold三日仅一次冻结原生Value诊断及lag96，同一连续过程。没有正式 Cold 模型预测，也没有据此更改路由或预算。
