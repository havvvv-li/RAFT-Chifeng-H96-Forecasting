# WP9-6 检索 Value 独立价值

正式结果目录仅含 144 个 checkpoint、48 个指标 JSON、48 个回执及批次日志和选择审计。src/runner.py 的 _prepared 调用检索后只把各尺度加权轨迹放入进程缓存，并不存盘。原 checkpoint 保存 state_dict、优化器、scaler、任务绑定及分数；不包含逐 Query Key 索引、Pearson、权重、原邻居 Value、加权 Value 或纯检索预测。src/evaluation.py 内的辅助检索诊断接口不是 R1-A 正式报告持久化路径。

因此 Key 相关性分布、Top-m 权重、邻居未来轨迹差异、纯检索相对 lag96、Uni/Multi 邻居差异均证据不足。最终预测输赢只能评价整条 RAFT 路径，不能归因于历史 Key 相似，或证明 Value 轨迹有独立增益。本次没有运行检索准备、模型前向或拟合。后续需经单独批准保存检索证据或做对照。

