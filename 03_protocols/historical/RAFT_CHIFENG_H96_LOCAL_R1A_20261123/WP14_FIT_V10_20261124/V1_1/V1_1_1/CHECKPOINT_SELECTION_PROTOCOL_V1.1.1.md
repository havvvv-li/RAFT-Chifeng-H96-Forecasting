# O/C 与 C 路线选择

每个 Fit 独立保存最低 Ordinary Val normalized MSE 的 Checkpoint-O，及最低 Cold-Val normalized MSE 的 Checkpoint-C。normalized MSE 为整域所有 n×96×3 个元素上 mean(((预测－目标)/Train SD)^2)，训练均值在残差中相消，三目标等权，结果用 float64 累加。每轮两域都使用完整固定轴，不做等权 Batch 均值。精确同分保留最早 Epoch。Max normalized RMSE、MAE、Ramp、相对于 lag96 的逐目标指标保留在诊断日志和 O/C 双域交叉评价。

C 路线每个组收齐 seed 0/1/2 各自的 C 结果，三个 seed 均通过同日期、同目标的 Ordinary ≤1.05 检查，含 PV 有效白天 Ramp MAE。组间按三个 seed 冷域 normalized MSE 的算术均值，同分使用既有稳定组 ID。若无合格组则 NO-GO。保持 O/C、尺度结构、实验规模、预算和 Ordinary 约束。

修订依据为研究者本轮指令，以及历史 V1.4.1、WP8.2/WP11 的 normalized MSE 口径。V1.1 的 max 和相对 lag96 复合键从排序移到报告，不能控制优化、调度、预算或选择。O/C 长期比较仍是开发指标。旧 Metric 的 LAST/O/C 与新身份不兼容，不跨版本恢复。

