# WP4 选择接口及验证

src/plan.py 依次提供 stage_a、select_lengths、stage_b、select_m、stage_r2。输入分数映射按 Fit(mode, length, m, seed, variant) 寻址，每值有 O/C 归一化 MSE。每个选择返回赢家及全部候选的三 seed 均值。完全同分时显式拒绝落地赢家，供后续按研究者冻结的同分规则处理。stage_b 的新任务和各路线引用分开返回，复用身份通过同一个 Fit 比较实现。

测试包含两路线 L 全同/全异及 m20 复用，R2 拟合边界 48/96，预注册空间的完整重叠计数见协议附录台账。未注入实际数据验证指标。

