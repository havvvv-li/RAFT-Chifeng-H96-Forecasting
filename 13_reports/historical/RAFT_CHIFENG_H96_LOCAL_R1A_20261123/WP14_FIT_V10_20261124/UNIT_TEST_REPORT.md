# 合成与门禁验收

六项核心测试全部通过，另有一项完整断点测试逐张量确认 O/C 与未中断运行一致。覆盖 720/96 时间合同、外生特征边界、原版三个尺度排名和权重一致性、Value 与投影、历史 Offset、梯度、缓存跨 Seed、逆归一化、独立 Checkpoint、拒绝 Final Test。RTX3050 合成 30 次 AdamW 更新通过。官方源码会发出已知 tuple assert 的 SyntaxWarning，冻结源码按原字节留存。

