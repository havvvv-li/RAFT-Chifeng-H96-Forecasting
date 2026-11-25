# Cold 主选与 Ordinary 非劣化

固定每 Epoch 分别评价两个域。C 槽比较三目标 RMSE / Train SD 的最大值，并列再比 Cold 相对 lag96 最大 MAE 及最大 Ramp MAE，最后保持最早 Epoch。配置间对三 seed 的各比较键取均值，再以稳定模型 ID 打破并列。O 按 Ordinary RMSE / Train SD 的三目标最大值独立选择，并列保留最早 Epoch。两槽交叉评价两个域。Cold 无预算、学习率或早停权。

各候选 C Checkpoint 的 Ordinary 要求三目标 MAE、RMSE、Ramp MAE 和 PV 白天 MAE/RMSE 均 ≤同 seed 的冻结 WP11 Multi L720 O 指标 ×1.05。基线为零时要求同项为零。三个 seed 必须分别满足。无候选满足即 NO-GO，不调低门槛。Cold 为单个连续过程，只能给选择性开发证据。

