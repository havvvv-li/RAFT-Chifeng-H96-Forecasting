# 归一化核验

在固定 Phys 263 日 Train 上按源码重算逐通道均值和总体标准差，与 12 个检查点的 scaler 数组逐元素精确一致。Uni 从 Wind/PV/Load 中取对应单通道，Multi 三通道分别标准化，Pearson 在表示构造后才跨时间与通道联合比较。Phys 已冻结的历史 mask 及夜间 PV 零值未改，334 日中保存的 149 个白天负值全部保留。

现有预测路径先标准化为 float32，再逆归一化回物理尺度。表内 evaluation_target 保留该评价空间，actual 为真实 Phys；每个域还原误差上界测试小于 0.0001。lag96 从同一原始 Phys 过去一天取值，并以 evaluation_target 计分，差异远小于模型间差距。

