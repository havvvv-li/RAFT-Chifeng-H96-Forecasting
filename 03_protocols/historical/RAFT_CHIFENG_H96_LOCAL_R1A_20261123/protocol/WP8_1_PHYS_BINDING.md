# WP8.1 Phys 数据绑定

研究者本轮仅批准指定开发文件的只读核验。实物通过后，Train、Ordinary Val 和 Cold-Val 统一登记 7dce433e2634cfb5a9c3a27fd71970f78f4c17cda83bd7cc720005dd44d3668c 作为 **待最终签发的 Phys 目标候选**。研究者未来须以受保护部署策略及 Ed25519 授权明确批准 historical_label_phys。这份文件和代码自身不构成签发。

Wind、Load、非夜间 PV 沿用原始观察；仅按既有历史 mask 将夜间 PV 置零。实物已应用该变换，加载器核验规则、使用原值，不重新应用转换、不重新计算太阳高度角、不裁剪非夜间负 PV。不拼接 Native，不使用归档 mean/scale。Train-only scaler 与 Train-only bank 在正式启用后的每次拟合中基于同口径的 Phys Train 建立。

授权里两个逻辑功率角色保留各自日期边界，但必须指向同一受信任的 Phys 哈希。容器只消费 2022-01-01 00:00 至 2022-11-30 23:45 的固定开发日网格。唯一允许的标签资产是已核验的 334 日交叉表。ECF-B2 沿用主口径，GB 仅辅助；标签不改分区、不参与模型、选样、loss 或检索。

R1/R2 训练、真实 Cold-Val 模型预测仍无授权。不存在任何由本工件产生的研究者公钥、部署策略或 grant。Final Test SEALED。

