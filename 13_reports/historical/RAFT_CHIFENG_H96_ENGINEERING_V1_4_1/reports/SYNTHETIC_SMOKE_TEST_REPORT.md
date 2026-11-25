# WP6 合成端到端执行轨迹

CPU 与 GPU 各有 Uni 和 Multi 的合成端到端测试。每个 L720 流程生成 28 个模拟 Train 日及 3+3 个模拟验证日，先按 Train 拟合变换，再构建 stride=1 候选。预计算分域检索、执行三个尺度的 Value 权重及预测器、用 MSE 反向并执行 Adam，比较参数哈希，保存并恢复 O/C/final。CPU 跑两轮，GPU 跑一轮。独立 O/C 槽用受控的交叉最优 epoch 进一步验证。测试产出的 Checkpoint 内容和模拟分数不纳入科研成绩。

