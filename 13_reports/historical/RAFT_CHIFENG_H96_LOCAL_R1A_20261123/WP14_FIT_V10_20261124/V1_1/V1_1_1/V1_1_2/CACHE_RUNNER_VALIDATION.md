# 缓存、恢复及只读 Dry-run

一次正式可复用 B1/B2 排名缓存已提交，覆盖24,433/68/3个Train/Ordinary/Cold Query、三个尺度、20邻居，完成全覆盖候选合法性与 B2 Load 共享核验。目标、Query、依赖、缓存数据与提交文件分别绑定。Dry-run 从磁盘读取已提交文件，并显式禁止调用 retrieve，三组 Train/Ordinary 六项既有张量契约和 normalized MSE 都通过。另按原始 Batch 边界各抽查一个 Train/Ordinary 批次，独立重排与缓存一致。真实 Dry-run 32.6秒，未创建优化器、无 Cold 模型调用。

8项定点合成回归验证 normalized MSE、三目标等权、O/C分离、同分、1.05各项门槛、中断恢复及跳过已完成项。没有重修 Checkpoint。正式 Runner 复用本目录已提交缓存；只读检查不调用正式入口。
