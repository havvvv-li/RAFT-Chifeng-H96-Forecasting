# P1 固定 Commit 和掩码证据

唯一本次源码依据为 bfe2320f5d719d1e2a024330de3410b370bbb2a9 的现有固定副本。官方 15 个已留档路径逐一复算 SHA256 及 Git blob SHA-1，未改用 main。行级映射见 OFFICIAL_STRIDE1_SOURCE_MAP.csv。源码有 label_len Decoder 前缀，prepare_dataset 在默认 with_dec=False 情况下取最后 pred_len 点，因此本实现只返回真正后续 H 点。

训练 raw 起点 i 是 Dataset item 的返回 index，不是打乱后的 Batch 序号或每日行号。官方 expand 范围偏移为 ±815；逐项 torch.where 裁剪、scatter 去重，再把得分设为 −∞。验证 mask 关闭。解释及全量证明见 RETRIEVAL_MASK_AUDIT.md。

