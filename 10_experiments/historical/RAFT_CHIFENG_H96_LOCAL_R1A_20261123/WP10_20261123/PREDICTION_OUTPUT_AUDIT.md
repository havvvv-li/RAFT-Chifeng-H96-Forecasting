# 输出与缓存格式

L720_PREDICTION_OUTPUTS.csv 有 122,688 行（12 模型、71 天、H96，Uni 各 1 通道，Multi 各 3 通道），target_time 使用 Phys 实际目标时刻。模型输出、目标和 hook 形状是 [B,96,C]，严格一致；没有转置错位、截断、填充或广播。详见时间和一致性审计。

MULTISCALE_BRANCH_OUTPUTS.npz 以 mode_sSeed_O 或 mode_sSeed_C 为键前缀，后缀说明物理值或归一化中间坐标。包含三尺度 Query、加权 Value、逐尺度投影、投影和、concat、头输出、末点 offset、纯检索与最终物理值。LOCAL_FORECAST_OUTPUTS.npz 提供局部分支。RETRIEVED_VALUE_TRAJECTORIES.npz 为每个 mode/date/period 中按 rank 排列的 20 个 Train 原始归一化 Value，顺序与两个检索 CSV 对齐。评估表中的检索轨迹由源码池化、去末点并加权后恢复 Query 水平，不能与原邻居的物理值混读。

