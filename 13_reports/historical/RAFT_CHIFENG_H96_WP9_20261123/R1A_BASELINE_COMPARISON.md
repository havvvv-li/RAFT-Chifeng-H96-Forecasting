# WP9-3/4 L720 RAFT 与 lag96

对每个目标日直接复制起报时已经观测的前一天 96 个 Phys 槽，与同域目标日比较。未裁剪白天负 PV。Phys 与开发标签哈希通过固定加载器验证。使用正式 runner 的同一 metrics、stratified_metrics 实现，所有时点有效，没有额外过滤。RAFT 历史评价物理目标从 float32 归一化反变换，实测目标与原 Phys 最大绝对差约 0.000050，lag96 保留定义中的原 Phys 精度。MAE/RMSE 对这一目标差异的绝对变化上界约 0.000050，远小于结论中的差距。

下表为三 seed 均值。RAFT 的三个 checkpoint 对本次各 Fit 指标完全相同，表中只显示 O 槽。负变化表示总体误差下降。完整 CSV 保留全部槽和种子，基线仅一个确定性结果；SD 是 RAFT 跨 seed 样本标准差。

| 模式/目标 | 域 | MAE 变化 | RMSE 变化 | R² 差 | 每 seed 逐日 RMSE 胜数 |
|---|---|---:|---:|---:|---|
| Uni-Wind | Ordinary | −29.8% | −25.7% | +0.758 | 55 / 56 / 53 |
| Uni-Wind | Cold | −55.4% | −49.6% | +2.538 | 2 / 2 / 2 |
| Uni-PV | Ordinary | +147.5% | +72.6% | −0.390 | 14 / 14 / 13 |
| Uni-PV | Cold | +104.6% | +39.9% | −0.366 | 1 / 1 / 1 |
| Uni-Load | Ordinary | −25.8% | −22.4% | +0.648 | 48 / 50 / 48 |
| Uni-Load | Cold | −45.3% | −45.1% | +1.954 | 2 / 2 / 2 |
| Multi Wind | Ordinary | −29.1% | −24.9% | +0.737 | 53 / 54 / 54 |
| Multi Wind | Cold | −50.5% | −46.7% | +2.435 | 2 / 2 / 2 |
| Multi PV | Ordinary | +162.9% | +80.4% | −0.444 | 13 / 13 / 13 |
| Multi PV | Cold | +116.9% | +41.1% | −0.380 | 1 / 1 / 1 |
| Multi Load | Ordinary | −26.2% | −23.0% | +0.664 | 46 / 51 / 50 |
| Multi Load | Cold | −45.8% | −45.6% | +1.967 | 2 / 2 / 2 |

按种子看，方向一致。风电和负荷的 lag96 R² 为负，RAFT 对其优势不等于充分预测能力。普通域 Uni 风电和负荷 RAFT R² 分别约 0.065、0.018。光伏 lag96 的普通及寒潮 R² 约 0.803、0.617，高于对应 Uni RAFT 的 0.413、0.251。两域三个目标的 RAFT Ramp MAE 均高于 lag96。

## Cold-Val 逐日 RMSE

每格为 lag96 ／ Uni 三 seed 均值 ／ Multi 三 seed 均值。每种模式的胜负在三个 seed 间一致。

| 日期 | Wind | PV | Load |
|---|---|---|---|
| 11-28 | 2039.59 ／ 1214.79 ／ 1215.27 | 49.51 ／ 71.45 ／ 86.61 | 676.19 ／ 385.84 ／ 381.49 |
| 11-29 | 1722.95 ／ 334.65 ／ 482.30 | 239.60 ／ 221.93 ／ 222.52 | 574.70 ／ 176.53 ／ 189.23 |
| 11-30 | 353.53 ／ 506.84 ／ 592.13 | 39.27 ／ 256.40 ／ 255.43 | 69.26 ／ 241.36 ／ 230.51 |

SEASONAL_NAIVE_RESULTS.csv、SEASONAL_NAIVE_DAILY_RESULTS.csv 和 SEASONAL_NAIVE_LABEL_STRATA.csv 提供基线全指标、逐日 MAE/RMSE、独立 ECF/GB 组别和有效天数/点数，未知保持独立。RAFT_LAG96_PER_SEED.csv、RAFT_LAG96_SEED_SUMMARY.csv 和 RAFT_LAG96_DAILY_RMSE.csv 覆盖全部逐 seed 和逐日结论。正式结果只保存逐日 MSE，因此逐日胜负采用 RMSE，RAFT 逐日 MAE 无法恢复。Cold-Val 三天为同一连续低温过程，C 路线涉及 epoch 和 L 选择，结果属于开发期。

