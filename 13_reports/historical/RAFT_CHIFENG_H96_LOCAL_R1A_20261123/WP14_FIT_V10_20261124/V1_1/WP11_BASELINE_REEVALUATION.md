# 冻结 WP11 基线重核

12 个冻结 O 槽先在父 Phys-v1 复播，原留存 Ordinary 预测的最大绝对误差全部为0。随后以相同冻结模型、Train-only scaler、同一权重和原 WP11 检索路径重新推理68天子版本；未启动拟合。Ordinary 非劣化固定同 seed Multi-O，候选和基线使用同一日期、同一派生目标及新 Query 口径。包括 PV 白天 Ramp 的评价由新 Runner 计算。每项权重指纹和回放误差保存在 WP11_BASELINE_REPLAY.csv。Cold 未重推理。

