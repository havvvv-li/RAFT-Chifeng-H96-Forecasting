# 合成测试

指定解释器 Python 3.10.18、PyTorch 2.2.2+cu121。8 项测试全部通过，详见 SYNTHETIC_TEST.log。
验证历史天气/未来候选逐点对齐、Train 合法边界、WP11 掩码、官方各尺度 Pearson 等价、改变目标功率时检索结果不变、目标专属/共享检索、联合 Value、缺视角门禁、PV 和日历规则、头部梯度、Checkpoints 分槽与双域交评、拒绝真实训练及 Final Test。
