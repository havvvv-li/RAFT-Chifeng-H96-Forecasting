# WP14-FIT V1.1.2 结果分析包

B0/B1/B2 各三 Seed，9 项已完成，共 180 Epoch，137,520 次更新。已验证每份回执、其输出 SHA256，按整域 normalized MSE 重核 O/C 所选 Epoch，并按普通 1.05 约束重核 C 路线。程序选中 B0。

- results/ARM_SELECTION_SUMMARY.csv 与 ORDINARY_NONINFERIORITY_BY_METRIC.csv 提供逐臂资格、匹配的 WP11 Multi-O 基准与各 seed 的门槛判定，包括 PV 白天 Ramp。
- results/EPOCHS_ALL_FITS.csv 提供收敛、LR、梯度。O_C_CROSS_EVALUATION_LONG.csv 提供双槽 × 双域 × 各目标指标。normalized_mse_all_targets 是联合值，随目标行重复，不能当成三个独立得分。
- fits 含原回执、交评、ECF/GB 事后分层和尺度权重。results/SCALE_WEIGHTS_LONG.csv 可直接分析 P4/P2/P1。
- baselines 含确定性 lag96、冻结 WP11 Multi-O 的三个 Ordinary 重放及检索诊断。历史无训练 D4-MS Ramp 衰退单列，不作为训练后结果。
- development_predictions 包含九个 Fit 的开发真实目标和 O/C 预测。NPZ 使用 allow_pickle=False，数组 [天,96,3]，通道 Wind/PV/Load，键如 C/Cold-Val/pred、Cold-Val/truth、Ordinary Val/dates。只在开发数据允许分享时上传。包不含模型权重、Train 原始数据、缓存或 Final Test。

## 交给 ChatGPT 的分析任务

1. 逐 seed 核对 Ordinary 1.05 非劣化是否通过。尤其检查 PV 白天 Ramp MAE，每个组必须三 seed 均通过才有资格按 Cold normalized MSE 均值比较。
2. 用同 seed、同域、同槽对比 B1−B0 与 B2−B1，分目标报告逐 seed、均值和样本标准差，区分原版 Power-only 检索贡献与天气匹配排序增量。
3. 对比 WP11 Multi-O 与 lag96，复核逐日表现、光伏白天/全天分项以及尺度权重。未来天气为 Oracle。
4. Cold-Val 三天属于一个连续过程，C 槽也用该过程选择。报告选择偏差，避免独立事件推断。ECF/GB 只作事后评价，Final Test SEALED。
