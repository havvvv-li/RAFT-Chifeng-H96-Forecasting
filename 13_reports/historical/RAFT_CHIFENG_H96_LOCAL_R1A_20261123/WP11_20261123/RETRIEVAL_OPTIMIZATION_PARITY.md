# 固定检索路径与数值对照

候选原始历史和目标使用同一 Train 张量的窗口视图。尺度张量分块分配，每块调用官方 decompose_mg。该函数的平均池化与最后位置 offset 都仅作用于单个候选，跨候选分块不会改变运算域。实际 scoring、归一化、mask、全候选 Top-m、稠密 Softmax、Value bmm 均直接调用固定官方 RetrievalTool.retrieve；不采用缓存分数、近似邻居或先区块 Top-m。

以原 prepare_dataset 为对照，Uni/Multi 合成窗口库逐元素比较尺度 Key/Value，再分别在训练及验证模式检查 Top-m 索引顺序、选中 Pearson、稠密权重及 Value 输出。四个场景最大误差均为 0，Top-m 顺序完全相同（CPU，2685 候选，四个起点含两端与内部）。RTX 实测使用同一 scorer，候选规模为 24,433；不会把小规模对照计时冒充正式规模计时。计划中的冻结检索结果只在同一 Fit 的优化轮之间复用，原版亦采用先预计算后训练的安排。

