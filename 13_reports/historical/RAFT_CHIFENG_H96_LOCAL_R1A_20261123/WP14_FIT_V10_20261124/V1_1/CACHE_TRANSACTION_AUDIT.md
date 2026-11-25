# 缓存与 Checkpoint 事务

批次用 Windows nonblocking 文件锁禁止并行启动，缓存拥有独立提交锁。先在同卷唯一 staging 目录保存 arrays 与 COMPLETE，刷新文件并校验后一次目录 rename。坏的已提交缓存隔离并停止当次调用；未提交 staging 原件隔离。缓存绑定派生目标、Query 哈希、天气与日历来源、完整 Train 索引掩码、代码和解释器/包/CUDA/驱动/GPU 指纹。B0 不建缓存，B1/B2 单 pass 共享各倍率 Power-only，以及 B2 Load 排名。合法缓存跨 Seed/Epoch，按原始索引定位，无须重排。真实 Dry-run 的子集缓存仅在内存，正式缓存尚未生成。

LAST 原子单文件容器绑定序列化数据 SHA256，严格 weights_only 反序列化。断点恢复核对 Fit、版本、发布清单、缓存与运行配置；恢复 CPU/CUDA RNG、优化器、模型、O/C状态和已提交日志。未完成 Epoch 从上一提交重放。保留损坏与中断残件并隔离。O/C 独立导出并双域交叉评价。完成回执校验输出后跳过；整机突然失电时 NTFS 磁盘与缓存写入一致性未模拟。

测试核对了故障注入下的缓存隔离、锁拒绝分支、已提交缓存复用、Checkpoint身份拒绝、O/C 独立及合成断点续跑。

