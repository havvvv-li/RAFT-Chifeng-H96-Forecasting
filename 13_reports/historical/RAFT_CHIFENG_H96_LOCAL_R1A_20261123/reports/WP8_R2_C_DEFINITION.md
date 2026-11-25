# WP8 R2-C 原生轨迹

R2-C 用相同参考配置的 L、m 和 Train-only 候选，取 period=1 的候选与 Query。原论文在各尺度分别执行片段 Offset、联合展平 Pearson、Top-m、温度 0.1 Softmax 和对应 Value 加权。period=1 平均池化为恒等映射，产出原始 H96 网格上的加权、去偏移轨迹。src/r2_c.py 加回起报 Query 的末点，返回 [B,96,C] 与检索诊断。对比完整 RAFT 时，这是 period=1 的投影前结果，外加 Query 的回平移。

此对照同时移除其它尺度、局部预测、各尺度学习投影和拼接线性头。完整 R1 与 C 的差异代表多项组件的联合贡献，不能解读为只删除融合头的净效果。D 则保留可训练头和局部支路，单独测试只保留 period=1。R1 多尺度保持 (4,2,1)，本轮未编辑 src/raft.py。由于每条 Value 先减去自己的末点，最后一个预测点在数值误差范围内固定等于 Query 末点。这是直接检索基线继承的末端约束，解释逐点误差时应说明。

predict 接受 period=1 且启用 Offset 的 Train bank，模式通过通道数区分。evaluate 只接受 Ordinary/Cold 两个开发域，返回与现有报告一致的归一化 MSE、反归一化逐通道指标和检索诊断。C 没有学到的权重，也不保存训练 checkpoint。同 (mode,L,m) 的两路线复用轨迹；随机和错配仍只作合成接口。验证在 Uni 和 Multi 分别比较了完整三尺度中 period=1 的 Top-m 索引与轨迹；未运行真实预测。

