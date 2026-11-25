# NO-FITTING

真实 backward、optimizer.step、正式拟合、Cold-Val真实模型预测、Final Test访问均为0。冻结权重历史基线只在Ordinary重放。Cold只用于固定检索与lag96确认，三日视为一个连续过程。真实缓存计算和真实前向均用 inference_mode，正式 PowerShell 命令未调用。合成独立回归不接收真实数据。
