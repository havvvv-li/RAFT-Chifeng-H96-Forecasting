# WP14 Layer A 证据复核与当前研究范围

## 1. 复核结论

本文件依据 V1.2.1 工作包中的：
- `WP14_LAYER_A/LAYER_A_PREREGISTRATION.json`
- `WP14_LAYER_A/RETRIEVAL_VIEW_RESULTS.csv`
- `WP14_LAYER_A/ORDINARY_SELECTION_FREEZE.json`
- `WP14_LAYER_A/WP14_LAYER_A_RESEARCH_REPORT.md`
- `WP12_PRE/PV_PHYS_V1_V2_COMPARISON.md`
- `WP12_PRE/PV_NEGATIVE_VALUE_AUDIT.csv`
- `WP12_PRE/PV_PHYS_V1_V2_POINTWISE_DIFF.csv`

Layer A 的 Ordinary Val、K=20 主要结果如下：

| 视角 | 定义 | Wind RMSE | PV白天RMSE | Load RMSE |
|---|---|---:|---:|---:|
| D0 | 原版共享Power-only | 817.09 | 166.25 | **279.06** |
| D1 | 目标专属Power-only | 1005.42 | 145.46 | 348.61 |
| D2 | Power+Calendar | 1068.82 | 143.99 | 322.61 |
| D3 | Power+Historical Weather | 917.98 | 154.58 | 338.05 |
| D4 | Power+Future Oracle Weather | **662.79** | **125.31** | 340.10 |
| D5 | Power+Historical Weather+Future Oracle Weather | 720.30 | 132.26 | 333.38 |
| D6 | D5+Calendar | 707.14 | 141.45 | 315.85 |
| D7 | D6+Continuous Cold-state | 732.33 | 153.39 | 321.69 |

PV 使用有效白天指标；其他目标使用全天指标。单位为原生功率单位。

## 2. 必须准确表达的结论

### Wind
- D4 是 Ordinary 主指标 RMSE 最优视角。
- D3 相比 D1 有改善，但仍明显差于 D4。
- D5/D6/D7 均未超过 D4 的 RMSE。
- D6 的 Ramp MAE 比 D4 更低，但其 RMSE 更差；按已冻结的主指标规则，不能据此把 D6 判为总体最优。

### PV
- D4 是有效白天 RMSE 最优视角。
- D2 相比 D1 有小幅改善，但仍差于 D4。
- D3/D5/D6/D7 均未超过 D4。
- D4-MS 后续无训练诊断出现白天 Ramp 退化，见 V10 诊断；该问题由 V1.1 的目标专属尺度权重及训练后 Ordinary 非劣化门槛处理，不得隐瞒。

### Load
- D0 是最优视角。
- D1-D7 均未超过 D0 的 RMSE。
- 不应强行为 Load 加入 D4 天气检索。

### 历史天气、日历和低温状态的证据边界
- D3/D5/D6/D7 检验的是这些变量作为**检索排序视角**的增量，不是它们作为预测模型输入的增量。
- 历史天气和日历仍可作为 B0/B1/B2 三组共同预测上下文。
- 当前 Layer A 不支持把历史天气、日历或低温状态作为 B2 必需的检索排序分量。
- D7 在 Ordinary 上没有胜过 D6；Layer A 的 Cold 一次性确认没有重新选择 D7，不能声称低温状态检索已在 Cold 上得到验证。
- Cold-Val 仅有 2022-11-28 至 11-30 一个连续过程，不作独立事件显著性推断。

## 3. 当前 B0/B1/B2 的真实信息路径

| 信息 | B0 | B1 | B2 | 是否进入检索排序 |
|---|---|---|---|---|
| 历史功率 L720 | 输入 | 输入 | 输入 | 是 |
| 历史气象 L720 | 输入 | 输入 | 输入 | 否，仅共同预测上下文 |
| 未来天气 H96 Oracle | 输入 | 输入 | 输入 | B2 Wind/PV 是；B0/B1 否 |
| 未来日历 H96 | 输入 | 输入 | 输入 | 否，仅共同预测上下文 |
| 连续低温状态 | 不输入 | 不输入 | 不输入 | 不使用 |
| ECF-B2/GB标签 | 仅事后评价 | 仅事后评价 | 仅事后评价 | 不使用 |

B1：原版共享 Power-only P=1/2/4 多尺度检索。  
B2：Wind/PV 使用目标专属 Power 相似度与未来 Oracle 天气相似度（D4）融合；Load 复用 D0 共享 Power-only 排名。每个检索查询仍读取完整 H96×3 联合 Value。

**准确定位：** 当前 WP14-FIT 是“历史功率检索 + 未来 Oracle 天气条件化检索 + 共同历史气象/未来天气/日历预测上下文 + 目标专属预测头”。不是“历史天气Key、日历Key、低温状态Key全部进入检索”的完整多视角检索。后者不得在当前成果中声称已经实现。

未来天气为事后 Oracle 上限条件，不是已核验的真实 NWP 预报；不得把当前结果称为真实业务日前天气预报能力。

## 4. Cold 一次性确认的解释

Layer A 冻结配置的 Cold 结果：
- Wind：D4 RMSE 411.23，D0 RMSE 926.92；
- PV白天：D4 RMSE 179.48，D0 RMSE 219.65；
- Load：D0 RMSE 363.96。

这只能作为同一连续低温过程上的描述性确认。Wind 的 D4 Cold 日内相关和差分相关仍需同时报告，不能只用 RMSE 宣称趋势已解决。不得利用这些结果重新挑选 D5/D6/D7 或重设融合权重。
