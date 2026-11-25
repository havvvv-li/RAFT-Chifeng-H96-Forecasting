# WP4 双检查点审计

> WP0–WP7 历史基线。R2-C、type1 和授权预检的当前状态见 [WP8 集中收尾](WP8_REPORT.md)。

O 和 C 分别使用 Ordinary Val、Cold-Val 整域逐元素标准化 MSE 的最小值，精确同值时保留最早 Epoch。各验证集均由 Train-fit 的同一组逐通道归一化参数变换。Multi 的拟合和选择均为三通道、时间和样本等权 MSE。评价反归一化后给出每个目标的 MAE、RMSE、MSE、R²、逐日 MSE、逐点 MAE 及 Ramp MAE。

Checkpoints 分别记录身份、Epoch、O/C 分数、模型、优化器和归一化器。每文件通过临时文件原子替换，输出任务目录拒绝意外覆盖；Final 每个有效 Epoch 更新；恢复使用 weights_only 并核验身份。Controlled fixture 的 Epoch 1 为 O 最佳，Epoch 2 为 C 最佳，实测两个独立槽加载不同权重。Uni/Multi CPU 和 GPU 合成流程保存并恢复全部三槽。

Ordinary 改善状态是停止逻辑的唯一验证反馈。官方 type1 scheduler 在每轮结束按 epoch 参数更新，不接收任何验证损失。详见未解决事项中的措辞冲突，未在这次适配引入任意指标驱动优化器行为。C 从不影响 LR、早停或预算。

