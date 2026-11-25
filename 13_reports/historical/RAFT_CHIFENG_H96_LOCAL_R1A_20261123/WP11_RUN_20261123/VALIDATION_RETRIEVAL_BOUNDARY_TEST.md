# 验证域检索边界

合成测试构造 Ordinary 68 个和 Cold 3 个 Query，调用的 `valid_cache` 仅接收 Query 输入与 Train bank。官方训练 mask 用于 Train 路径，验证保持 Train-only 候选并关闭训练重叠 mask。预测及 loss 单独取得目标，读取开发域真实目标的调用位于手动正式模式。时间与索引沿用冻结 WP11 验收。

