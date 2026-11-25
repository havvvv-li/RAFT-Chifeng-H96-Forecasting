# Phys、开发标签、Train-only scaler

Phys SHA256 7dce433e2634cfb5a9c3a27fd71970f78f4c17cda83bd7cc720005dd44d3668c。开发标签 SHA256 8075bfa0d79cb6a31a2ec6d9d598b4430056b0b77610f2bb996851de204bd8a5。哈希按原 Asset 字节计算。
Train 前缀精确覆盖 2022-01-01 00:00 至 2022-09-20 23:45，25,248 个连续 15 分钟点，通道 Wind、PV、Load。读取的是冻结 Phys 目标；Scaler.fit_train 仅接收各模式的 Train 数据，未载入容器保存的历史尺度。
每 Fit 的正式代码也只用 Train 均值和标准差；寒潮标签与昼夜分层仅用于研究者启动后的开发域评价。
