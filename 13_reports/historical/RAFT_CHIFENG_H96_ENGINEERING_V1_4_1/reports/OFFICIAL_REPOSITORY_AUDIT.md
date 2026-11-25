# WP1 官方源码、Commit 和 License

官方仓库 archon159/RAFT，默认分支 main。固定 Commit bfe2320f5d719d1e2a024330de3410b370bbb2a9，时间 2025-05-12 09:17:27 UTC，提交说明 Update README.md。PMLR Software 链接和上游 README 互证。README 指向 arXiv 2505.04163，models/RAFT.py 旧类说明中的 2205.13504 是与项目溯源不符的残留引用。[Commit](https://github.com/archon159/RAFT/commit/bfe2320f5d719d1e2a024330de3410b370bbb2a9) · [PMLR 条目](https://proceedings.mlr.press/v267/han25d.html)

本机网络 DNS 无法解析 GitHub，已通过 GitHub 连接器读取固定 Commit 的文件原始 Base64，并逐一核对 Git blob ID。evidence/upstream 保留 MIT License 全文及已审计的预测主链文件。官方入口 run.py 的原始字节在 evidence/upstream/run.py.txt。License 为 MIT、Copyright (c) 2024 Seungeon Lee。移植源码在包内与该声明一并分发。

调用链为 run.py → exp/exp_long_term_forecasting.py → data_provider、models/RAFT.py → layers/Retrieval.py，工具模块包括学习率、评估、DTW、时间特征、参数打印及可选增强。当前工程只执行官方合成对照的模型和检索方法。

- Top-m 在训练前按每次拟合配置预计算，训练 forward 读取 train 模式的该缓存。它不由反向传播更新，但会改变训练输入及已学习参数，m1、m5、m10 必须分别拟合。
- Pearson 在每个尺度将时间与通道联合展平后做整体去均值与 L2 归一，再计算点积。Multi 并非逐通道分别检索。
- 偏移在 Query/Key/Value 各尺度独立扣除池化后的末点，预测最后恢复原 Query 的末点。参数在通道间共享，三通道联合性主要来自联合检索和共同损失。
- 官方默认 Adam、MSE、LR 1e-4、batch 32、10 epochs、type1、m20、三尺度，验证最优检查点，官方早停调用已注释。论文的验证参数选择和赤峰双路线、双检查点见协议，不能以 README 默认 m 代替 R1-B。

