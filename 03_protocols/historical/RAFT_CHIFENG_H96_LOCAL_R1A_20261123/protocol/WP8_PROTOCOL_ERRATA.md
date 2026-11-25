# V1.4.1 正式勘误 WP8-E1

研究者于 2026-11-23 指定以下收尾。基础协议仍为 V1.4.1。本勘误在学习率调度和 R2-C 输出定义两处覆盖原协议、配套任务书、选择政策及启动提示词中的歧义。基础协议原文和原 SHA256 清单用于溯源。

1. **R2-C** 使用 period=1 的原生 96 点加权 Value 轨迹。在 Train-only 库上按对应 O/C 配置的 L 和 m 检索，保留原 Pearson、Top-m、温度 Softmax 和各片段偏移。预测末端加回 Query 的原始末点偏移，直接产出 H96。没有可学习投影、局部线性或融合头。R1 保留完整 {1,2,4}。
2. **type1** 使用上游固定逐 Epoch 学习率。初始 Adam LR 为 0.0001，第 e 个 Epoch 结束更新为初始 LR × 0.5^(e−1)，e 从 1 开始。Ordinary Val 用于早停、Checkpoint-O 和 O 路线选择。Cold-Val 用于 Checkpoint-C 和 C 路线选择，不参与学习率与早停。其余训练参数沿用 V1.4.1。

R1 唯一拟合仍为 84–120、R2 新增拟合仍为 48–96。R2-C 无拟合。正式训练签发与 Final Test 权限保持独立。当前为 PREPARATION_ONLY，Final Test SEALED。

