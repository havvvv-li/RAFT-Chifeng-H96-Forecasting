# 资源与执行

冻结 cache 大小 70,769,908 B，复用完整 Train 的已存候选。重算 71 个开发 Query 的得分和相位参考；Train 内 191 个唯一 raw start 作固定子样本前向，另按既定三分层选 12 个锚点做评分机制拆解。按 batch 16 做干预；回放用原 batch 32。CUDA 12.1 / Torch 2.2.2+cu121 / cuDNN 8801，GPU NVIDIA GeForce RTX 3050 Laptop GPU。回放与检索阶段合计约 349.6 s；以下显存数据仅为检索阶段，回放阶段的峰值没有保存。检索峰值 torch allocated 1.193 GiB，reserved 1.301 GiB。补充阶段实测见 SUPPLEMENT_EXECUTION.log。初次启动在读取权重前发现 cache 身份字段绑定的是提交回执的摘要，从源码和现存回执确认后仅校正 WP15-A 读取校验。模型诊断首次运行在已保存 9 个 Fit 结果后，因同名诊断模块解析冲突中断；修正 WP15-A 模块名后从保留结果接续检索，无需重跑主回放。正式资产未覆盖。
