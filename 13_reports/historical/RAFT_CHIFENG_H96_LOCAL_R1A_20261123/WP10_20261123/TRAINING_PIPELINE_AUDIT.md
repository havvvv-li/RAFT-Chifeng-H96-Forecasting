# WP10-1 训练机制与预算

原始论文为 Han 等《Retrieval Augmented Time Series Forecasting》，ICML 2025。固定官方 Commit bfe2320f5d719d1e2a024330de3410b370bbb2a9 已保存在现有发行 evidence/upstream。赤峰正式入口加载同发行 src/runner.py、src/raft.py 与 R1_CONFIGS.yaml。依据论文 §3.2–3.3、§4.1、附录 A 表5、附录 B 表6，及固定版本的 run.py、data_provider/data_factory.py、data_provider/data_loader.py、exp/exp_long_term_forecasting.py 和 utils/tools.py。[论文](https://proceedings.mlr.press/v267/han25d.html) · [全文和附录](https://arxiv.org/html/2505.04163v1) · [固定 Commit](https://github.com/archon159/RAFT/tree/bfe2320f5d719d1e2a024330de3410b370bbb2a9)

| 项目 | 官方与论文 | 赤峰正式 R1-A |
|---|---|---|
| Query | 官方 Dataset 每滑动一步构造一个完整 L+H 窗口；论文检索候选 stride 1 | 每天仅一个学习 Query，起报前一日 23:45；Train 记忆库候选仍 stride 1 |
| Batch | 32 是 run.py 默认值。官方 DataLoader 随机打乱、drop_last=False。论文参数表未将 32 固定为所有数据集的报告设置 | 32。每 Epoch 对日样本执行完整 randperm 后 split，最后不足 32 的批保留 |
| Epoch | 10 是 run.py 默认值。论文表6不提供逐配置 Epoch 或真实训练更新日志 | 10 上限。实际 48 项全部执行 10 轮 |
| Optimizer / Loss | 代码 Adam、MSE；论文式9对真实目标 MSE | Adam、归一化逐元素 MSE，梯度仅 Train |
| Learning rate | CLI 默认 1e−4；论文表6按数据集/H 验证选择，ETTm1 H96 报 L720、LR 1e−2、m1 | 冻结 1e−4、m20。并非直接复用 ETTm1 的实际论文配置 |
| Scheduler | CLI type1。每轮末按初始 LR × 0.5^(e−1) | 等价机制，每轮末在保存后设置，不使用验证指标 |
| Early stopping | patience 10 是 CLI 默认，official long-term 训练内部早停注释，保留验证最优 | O 域严格改善监控、patience 10，不可能在当前 10 轮上限内提前截断；C 仅记录检查点 |

ETTm1 是与赤峰同为 15 分钟的参考。固定官方 loader 的 Train 为 12×30×24×4=34,560 原始点。表5列 34,369，与默认 L96/H96 的滑窗数 34,560−96−96+1 相符；这是共同核对，不能把表5列当作所有 H/L 的原始点数或真实优化步数。按论文表6的 ETTm1 L720/H96 代入官方 loader，得到 33,745 个学习 Query。条件式沿用代码默认 Batch 32/10 轮，则每轮 1,055 批，总 10,550 步。以 ETTh1 为交叉例，Train 8,640 原始小时点，L720/H96 得 7,825 个 Query，Batch 32 时 245 批/轮。两者均为源码重建，论文运行实际 step 日志不可得；窗口高度重叠也不等于独立样本。

赤峰实地时间索引重建得 L96/192/336/720 分别 262/261/259/255 天，实际尾批 6/5/3/31，9/9/9/8 批/轮。randperm 是无放回全排列；由源码及保存 Adam 步数核验 90/90/90/80 步，未发现丢尾批或重复 Query 机制。逐轮实际排列没有日志。

## 证据强度

- 第 e 轮结束调用 type1，首轮末设置初始 LR，第二轮后开始减半。因此前两轮实际都用 1e−4，第 3 轮用 5e−5，第 10 轮实际用 1e−4 / 256 = 3.90625e−7。保存发生在本轮调度之前。保存证据与重建一致。
- L720 的初始两轮共有 16 步。其余 64 步使用递减 LR。以 LR 系数之和衡量，80 步约为 23.97 个初始步长单位的名义总量；Adam 的实际参数位移并不等于这个数。
- 比较口径下 ETTm1 每轮批数约为当前 L720 的 132 倍。每日预测采样符合预注册，但按轮衰减把优化机会强烈压缩。Batch=32 没有丢数据，但对 255 个日样本每轮仅 8 次更新；现有数据不支持断言更小批一定更好。
- WP9 核验全 48 项两域第 10 轮仍刷新最优，支持预算可能提前耗尽。原归档无逐轮 Train/Ordinary 轨迹，无法证明欠拟合、量化最后一轮改进或归因于单一调度因素。

