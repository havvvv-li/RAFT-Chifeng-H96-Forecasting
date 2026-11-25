# WP4 输出模式

拟合标识为 mode、length、m、seed、variant。O.pt、C.pt、final.pt 分别保存 identity、epoch、model、optimizer、scores、scaler_mean、scaler_scale。防止同一身份的旧运行被重新覆盖依赖为其提供独立输出目录。评价结果以 checkpoint × ordinary/cold 组织，包含 normalized_mse 和逐通道反归一化指标。纯合成标签测试同时覆盖正、负、未知和空组。下游串联依赖阶段 A/B 已执行时传入每个 Fit 的 O/C checkpoint 对域损失表。当前所有示例测试分数为合成。

