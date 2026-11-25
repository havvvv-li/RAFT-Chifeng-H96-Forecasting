# 资产身份

复核现有 LOCAL_R1A_APPROVAL.json 的冻结制品指纹及 WP9 正式选择审计 SHA256，再逐项核对选中 12 个 Fit 的原始回执与全部产物指纹。WP10_MODEL_REGISTRY.csv 含三槽文件哈希及有序 state_dict 指纹。三个槽在每次拟合内模型张量一致，回放只加载等价的 O 权重用于推理。文件和内存权重均受检查，后者在梯度和推理完成后仍逐张量一致。

WP10_DATA_IDENTITY.csv 记录固定 Phys、开发标签的指纹与日期边界。Phys 只含 01-01 到 11-30，标签 334 天。复用统一 263/68/3 日分区和现有发行的 WP8.2/本地授权链，未重新盘点旧工作。上游及训练设置来源见 TRAINING_PIPELINE_AUDIT.md。

