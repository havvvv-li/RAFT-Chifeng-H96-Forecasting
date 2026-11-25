# WP11-RUN V1.1 检查点恢复

Uni-Wind seed 0 的训练日志有 10 轮、7,640 次更新。O/C/Final 槽位对应 Epoch 3/4/10。原正式 Runner 将 PyTorch 的 TorchVersion 对象序列化到 binding。版本字段改用普通字符串，固定训练逻辑和参数沿用验收版本。

恢复入口只接受原始白名单、已验收 Dry-run、已知首个 Fit、已记录失败类型及三份已核对的原检查点哈希。恢复时核对每轮的完整 raw index 和更新次数、检查点选择分数与 Adam step、尺度数据及所有模型张量。严格反序列化在读取前只替换 ZIP 内数据描述中的 TorchVersion 构造为原版本字面量，张量存储成员原字节复制。全程使用 weights_only=True。

手动启动后，首个 Fit 先在 staging 补算 O/C/Final × Ordinary/Cold 交叉评价。恢复成功后保留原始 Fit 目录和失败回执于 FIRST_FIT_RECOVERY，新的完成回执绑定文件哈希。之后继续原白名单中的其余 11 项。再遇到其他失败时保留现场并停止。验证数据仅限开发集。

原 V1.1 准备审计 ZIP 是修复前档案，未改写。本次补充文件哈希见 CHECKPOINT_RECOVERY_SHA256.txt。
