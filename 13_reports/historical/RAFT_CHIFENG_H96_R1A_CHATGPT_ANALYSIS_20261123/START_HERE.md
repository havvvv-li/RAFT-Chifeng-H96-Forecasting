# 赤峰 H96 RAFT R1-A 结果分析包

正式 R1-A 完整 48 项。四模式、四种历史长度、m=20、三个 seed。请结合基础协议与 WP8-E1 勘误分析。

- R1A_LENGTH_SCORES.csv 记录按模式、路线、L 分组的三 seed 选模 MSE、均值及样本标准差。
- CROSS_CHECKPOINT_METRICS.csv 记录 O、C、final 在 Ordinary Val 和 Cold-Val 的交叉评价。normalized_mse_all_channels 是归一化全通道汇总，对 Multi 的三通道行重复，汇总时按 Fit/Checkpoint/Domain 去重。mse、rmse、mae、r2、ramp_mae 是逐通道物理尺度指标。
- DAILY_MSE.csv 是逐目标日的逐通道 MSE。LABEL_STRATA_METRICS.csv 列出 ECF 与 GB 各自的正、负和未知组，days 为分组样本天数，空白指标表示空组或指标未定义。COLD_VAL_LABELS.csv 只列三日。
- fit_reports/ 保留 48 个指标原文件，另有逐时点误差汇总与 checkpoint epoch。FIT_INTEGRITY_INDEX.csv 保留回执、指标和三个检查点的已核验 SHA256。RUN_PROVENANCE.json 记录本次运行的来源指纹。
- R1A_SELECTION_AUDIT.json 保留可用于复核的选择输出。O 只用 Checkpoint-O 的 Ordinary 归一化 MSE，C 只用 Checkpoint-C 的 Cold 归一化 MSE，均取三 seed 均值。

## 可直接给 ChatGPT 的分析请求

请先复核 48 项完整性和 O/C 的 L 选择。按模式报告四种 L 的三 seed 均值、离散程度、相邻差距与相对 L96 变化。再区分同域选择成绩和交叉评价，比较 O/C/final 的差异。Multi 与 Uni 逐通道对比使用相同目标的物理尺度指标。请注明每项结论使用的文件、域、checkpoint 和汇总层级。Cold-Val 三天属于同一次过程，三个 seed 与 288 个点不能作为独立寒潮事件；C 已使用该域选 epoch 和 L，存在选择偏差。ECF 主口径和 GB 辅助口径分别报告，勿将标签合并。仅分析 R1-A；R1-B、R2 待另行授权，Final Test 封存。
