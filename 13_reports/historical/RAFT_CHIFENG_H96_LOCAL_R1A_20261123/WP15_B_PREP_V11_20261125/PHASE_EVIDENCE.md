# P1 固定相位实验原始证据

| 证据 | 结论 |
|---|---|
| 上级工程 protocol/01_PROTOCOL_V1.4.1.md、src/data.py 的 windows()、src/formal_runner.py 训练入口 | 原 R1-A 按自然日枚举，历史末点是目标日 00:00 前一个 15 分钟格。L720 可用 Train Query 为 255，只包含 23:45 起报，采用普通样本损失。|
| WP10_20261123/L720_QUERY_INDEX.csv、WP11_20261123/TRAIN_QUERY_STRIDE1_INDEX_L720.csv | 255 个起报时间完全相同，第一条固定相位为 2022-01-08 23:45。WP11 全相位 24,433 个窗口，覆盖 96 个相位。|
| 相邻工作目录 RAFT_CHIFENG_H96_LOCAL_R1A_RUNS/Multi__720__20__{0,1,2}__full 的 TASK_RECEIPT.json 与 CHECKPOINT_METRICS.json | 历史三个 Multi Fit 回执已定位。WP9 的 R1A_CONVERGENCE_AUDIT.md 确认 L720 运行 10 Epoch，每轮 8 步，原逐 Epoch loss 未保存。|
| 相邻 RAFT_CHIFENG_H96_WP9_20261123/RAFT_LAG96_PER_SEED.csv | 随包 HARD_PHASE_R1A_L720_METRICS.csv 逐 Seed、O/C/Final、普通及寒潮、三目标，保留历史原口径。|

R1-A 与 WP14 B0 的模型、目标版本、输入和优化预算同时不同，历史结果无法隔离固定相位本身的作用。E4 只改变原 B0 的逐样本 point loss 权重。同一 Seed、同一 Epoch 的样本排列沿用 B0 公式，全部窗口包括尾批均参与。23:45 对应相位 95，原始峰值 1.25，归一化后的实际峰值另记录在只读回执。历史 R1-A Multi C 槽三种子平均 RMSE，Ordinary 的 Wind/PV/Load 为 712.15/194.07/237.86，Cold 为 829.13/201.88/279.74，原历史 Phys 口径。
