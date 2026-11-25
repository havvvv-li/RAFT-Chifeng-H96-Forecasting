# Loss 与评价尺度

官方训练路径使用 MSE。赤峰正式代码用逐模式 Train-only 均值/标准差归一化，预测和 y 形状均为 [B,96,C]。四模式各自 Train Batch 诊断实测一致。Multi 的 MSE 是样本、96 步和三通道归一化残差平方的等权均值；单通道 Uni 的 MSE 无跨通道平均。从整体 Multi 归一化 MSE 不能直接判断单目标优劣，比较分模式目标须用同目标逐通道物理尺度指标。

验证先计算归一化 MSE 用于配置/检查点选择，随后还原物理值计算逐通道 MAE、RMSE、MSE、R²、Ramp MAE。Cold 不进入梯度、优化器、调度、早停或 scaler。未发现目标广播、错误裁剪、转置或归一化域混用。梯度审计在 seed0 每模式一个合法 Train Batch，仅使用 torch.autograd.grad 读取梯度，未构建优化器，也未对开发验证域反传。

