# RAFT赤峰H96训练样本构造修订与训练配置优化协议

**版本：WP11 V1.0**  
**研究对象：** 赤峰2022年风电、光伏、负荷  
**模型：** ICML 2025 RAFT完整架构  
**任务：** L720 / H96 / 15分钟分辨率  
**协议状态：** FINAL CANDIDATE / ENGINEERING PREPARATION ONLY  
**正式拟合：** NO-GO  
**Final Test：** SEALED

---

## 1. 研究目的与问题定位

R1-A已完成48项拟合。WP10只读审计确认：

- L720每日监督Query为255个，每Epoch 8个Batch，10 Epoch共80次优化器更新；
- 检索记忆库已有24,433个步长1 Key-Value候选；
- R1-A训练Query并未采用原版RAFT数据加载器的步长1滑动窗口；
- 时间索引、Offset、Train-only归一化、Loss维度、Value对齐及梯度连通性通过现有审计；
- WP10没有证明欠拟合，但第10 Epoch仍刷新Ordinary Val与Cold-Val最优，且学习率已衰减至3.90625e-7；
- Uni-PV原始P1检索Value优于lag96，但完整RAFT没有保留该优势。

因此，WP11首先修订监督训练Query构造，恢复原版RAFT的滑动训练组织及对应检索掩码，再开展受控训练配置优化。不得把训练Query数量增加解释为独立样本或独立事件数量增加。

## 2. 官方源码依据与实现映射

固定官方仓库：
`https://github.com/archon159/RAFT/tree/bfe2320f5d719d1e2a024330de3410b370bbb2a9`

必须以固定Commit核验以下文件，不得改用未经核验的main分支：

| 官方文件 | 关键行为 |
|---|---|
| `data_provider/data_loader.py` | `Dataset_Custom.__len__ = len(data_x)-seq_len-pred_len+1`；`__getitem__(index)`以index为起点构造连续seq_x及未来seq_y，并返回index |
| `data_provider/data_factory.py` | Train DataLoader shuffle=True，drop_last=False |
| `exp/exp_long_term_forecasting.py` | 每个训练Batch把index传给RAFT，调用`mode='train'`；每个epoch遍历完整train_loader |
| `layers/Retrieval.py` | `prepare_dataset`逐个训练窗口构造Key和未来Value；训练时依据Query index构造官方重叠屏蔽 |
| `run.py` | Batch=32、Epoch=10、LR=1e-4、type1等属于CLI默认值，不等同于论文所有数据集的最优设置 |
| `utils/tools.py` | type1学习率调度按Epoch衰减 |

论文—代码的详细参数解释继承WP1/WP10审计，不在WP11擅自改写论文结论。

## 3. 两类滑动窗口必须区分

### 3.1 监督训练Query（本次修订对象）

每个训练Query包含L点历史和紧随其后的H点监督目标。Query起点每次移动一个15分钟点：

\[
X_i = x[i:i+L]
\]

\[
Y_i = x[i+L:i+L+H]
\]

数组采用Python左闭右开区间。Query最后一个历史观测时间为`t[i+L-1]`，预测目标为`t[i+L]`至`t[i+L+H-1]`。

### 3.2 检索记忆库Key-Value

每个候选与监督Query使用相同的起点索引i：

\[
K_i=x[i:i+L],\qquad V_i=x[i+L:i+L+H]
\]

记忆库候选步长仍为1。恢复监督训练步长1后，训练Query索引与候选Key-Value索引一一对应。

**不得将“记忆库候选步长1”误称为“监督训练Query已采用步长1”。R1-A只实现了前者。**

## 4. 冻结数据与窗口数量

Train：2022-01-01 00:00至2022-09-20 23:45，共263天、25,248个15分钟点。

H=96。对长度L，完整训练窗口数量：

\[
N_{\mathrm{query}}=N_{\mathrm{Train}}-L-H+1
\]

| L | 步长1监督Query | Batch=32，drop_last=False | 每Epoch更新 | 10 Epoch更新 |
|---:|---:|---:|---:|---:|
| 96 | 25,057 | 784 | 784 | 7,840 |
| 192 | 24,961 | 781 | 781 | 7,810 |
| 336 | 24,817 | 776 | 776 | 7,760 |
| 720 | 24,433 | 764 | 764 | 7,640 |

WP11正式训练候选固定L720，因此主配置为：

- Train Query：24,433；
- 每Epoch：763个完整Batch + 1个17样本尾Batch；
- 每Epoch优化器更新：764；
- 10 Epoch：7,640次更新。

R1-A L720每日对齐训练Query为255，每Epoch 8个Batch、10 Epoch 80次更新。该历史结果保持不变，作为历史基准。

**注意：** 24,433是高度重叠的监督窗口数，不是24,433个独立样本或独立天气事件。相邻Query的历史输入重叠719/720点，未来目标重叠95/96点。

## 5. 训练Query时间相位与H96定义

步长1训练的Query起报时刻覆盖Train可用区间内每个15分钟时刻。每个Query依然是“L点历史→未来连续96点”的直接预测，不是单步滚动预测。

L720时：
- 第一个Query历史起点：2022-01-01 00:00；
- 第一个Query最后观测：2022-01-08 11:45；
- 第一个目标：2022-01-08 12:00至2022-01-09 11:45；
- 最后一个Query最后观测：2022-09-19 23:45；
- 最后一个目标：2022-09-20 00:00至2022-09-20 23:45。

其中，起报时刻为23:45、目标从次日00:00开始的训练Query共有255个（2022-01-09至2022-09-20），它们是步长1训练Query的子集。

训练Query覆盖全天96个起报相位，而正式验证只采用23:45起报。这是恢复原版滑动训练方式后必须披露的训练—评价相位差异，不得隐去。WP11需生成起报时刻相位频数表。不得擅自把训练Query改回每日一步，也不得将验证改成每15分钟一次。

## 6. 原版检索记忆库与训练重叠屏蔽

### 6.1 记忆库

- 仅使用完整Train窗口；
- Key长度L=720；
- Value长度H=96；
- 候选步长1；
- 候选数24,433；
- Key与Value必须连续且不越出Train；
- Uni每个目标独立记忆库；Multi为风光荷三通道联合记忆库；
- 不将Ordinary Val、Cold-Val或Final Test加入记忆库。

### 6.2 官方训练掩码

官方固定Commit的`layers/Retrieval.py`使用：

```python
sliding_index = torch.arange(2 * (seq_len + pred_len) - 1)
sliding_index = sliding_index + (
    index - seq_len - pred_len + 1
)
sliding_index = torch.where(sliding_index >= 0, sliding_index, 0)
sliding_index = torch.where(
    sliding_index < n_train, sliding_index, n_train - 1
)
self_mask.scatter_(1, sliding_index, 1.)
sim = sim.masked_fill_(self_mask.bool(), float('-inf'))
```

对L=720、H=96：

- `L+H-1=815`；
- 每个Query索引i屏蔽候选起点`[i-815, i+815]`；
- 区间两端均包含；
- 理论跨度1631个候选索引；
- 越界索引按官方实现裁剪到0或`n_train-1`，重复索引由scatter自然合并；
- 掩码的目的，是排除候选Key-Value完整足迹与当前Query的历史+目标足迹发生重叠的候选。

Query和候选必须使用同一原始Train时间轴的起点索引。**禁止将Query重新编号为每日样本序号后直接传入该掩码。**

Codex必须对所有24,433个Query逐一验证：
1. 自身候选被屏蔽；
2. 所有与Query完整`[i, i+L+H-1]`足迹重叠的候选被屏蔽；
3. 所有不重叠候选未被额外屏蔽（边界裁剪按官方规则）；
4. Top-m=20可用候选充足；
5. 自编掩码与固定官方源码输出逐Query完全一致。

### 6.3 训练记忆库的因果口径

沿用此前已确定的原版规则：训练Query对完整Train记忆库检索，只屏蔽与当前Query完整足迹重叠的候选。**这不是逐Query严格历史截断的在线因果检索。** 不得将其描述为严格因果检索，也不得擅自改造成严格历史截断。

Ordinary Val和Cold-Val查询时，记忆库仍仅为Train；由于Train整体早于这两个验证域，验证检索不存在未来分区进入记忆库的问题。

## 7. 数据划分、评价与时间合法性

保持既有划分：

| 分区 | 时间 | 规则 |
|---|---|---|
| Train | 01-01—09-20 | 步长1监督训练；步长1 Train-only记忆库 |
| Ordinary Val | 09-21—11-27 | 每个目标日一次，前一日23:45起报，H96 |
| Cold-Val | 11-28—11-30 | 每个目标日一次，前一日23:45起报，H96 |
| Final Test | 12-01—12-31 | SEALED，不读取 |

验证仍为每日一次，不使用验证目标未来功率构造检索记忆库。后续日期的历史输入可以包含此前已经观测完成的验证日期真实功率，这是滚动日前业务中可用的历史观测，不等于把验证目标提前放入记忆库。

ECF-B2仍为寒潮主评价口径，GB仍为辅助评价口径。标签不作为模型输入、检索Key、候选筛选、样本权重或门控变量，不重新计算标签。Cold-Val三天仍为同一个连续低温过程。

## 8. WP11拟议训练配置（尚未授权）

为隔离训练样本修订与学习率影响，第一轮候选固定：

| 项目 | 候选设置 |
|---|---|
| 架构 | 完整RAFT，保持WP8.2实现 |
| L/H | 720/96 |
| 监督训练Query | stride=1 |
| 记忆库Key-Value | stride=1 |
| Top-m | 20 |
| Temperature | 0.1 |
| Periods | {1,2,4} |
| Batch | 32 |
| drop_last | False |
| Epoch | 10 |
| Optimizer | Adam |
| Loss | MSE |
| Scheduler | 官方type1，三组保持一致 |
| Learning Rate候选 | 1e-4、1e-3、1e-2 |
| Seeds | 0、1、2 |
| 模式 | Uni-Wind、Uni-PV、Uni-Load、Multi |

拟议候选矩阵：3个LR × 4种模式 × 3个Seed = 36项拟合。每项L720、10 Epoch为7,640次更新；整个候选矩阵合计275,040次更新。

1e-4是R1-A原配置；1e-3是中间候选；1e-2来自WP10所核对的论文ETTm1 H96参数表，是需要验证的候选，不代表适合赤峰的已知最优值。三组必须使用相同采样、Batch、Epoch、Optimizer、Scheduler、架构、记忆库和Seed配对。

本矩阵仅用于工程准备、资源估算和研究者审阅。正式拟合前，Codex不得启动任何候选任务。若资源评估显示36项不可行，Codex只提交可行的分阶段替代矩阵和成本，不得自行缩减或改写任务数。

Batch=16/8对照、Epoch延长、Scheduler替换、Top-m变化均不纳入本轮第一矩阵；是否开展待第一轮结果和资源证据审阅后另行决定。

## 9. Checkpoint和模型选择

沿用双目标用途：

- O：每个Fit按Ordinary Val MSE保存最佳Checkpoint；Ordinary Val负责LR/配置选择。
- C：每个Fit另存Cold-Val MSE最佳Checkpoint，仅作为寒潮专项最佳状态及交叉评价，不用于选择LR、架构、Batch或全局配置。
- Final：保存第10 Epoch状态。

三个Checkpoint分别在Ordinary Val和Cold-Val上交叉评价。Cold-Val只有一个连续过程，不允许通过反复查看C指标调整全局配置。Final Test继续封存。

每Epoch必须记录Train Loss、Ordinary Val Loss、Cold-Val只读Loss、LR、优化器更新次数、梯度范数、耗时、峰值显存及Checkpoint身份。不得静默延长Epoch。

## 10. 工程资源与性能验收

Codex必须在实际RTX 3050 Laptop 4GB、既有PyTorch 2.2.2+cu121环境中测量，不得只根据理论复杂度估时。

必须测量：
- Train滑窗索引构建时间；
- Uni/Multi完整记忆库构建时间及CPU RAM峰值；
- 一个完整训练Batch的检索相似度耗时；
- 一次模型前向、反向（无optimizer.step）耗时；
- Ordinary Val 68个Query完整评价耗时；
- Cold-Val 3个Query只读评价耗时；
- CUDA allocated/reserved峰值；
- CPU RAM峰值；
- 单Epoch估时；
- 单Fit 10 Epoch估时；
- 36项矩阵总估时，给出中位、保守上界及测量方法。

官方检索按所有候选计算Pearson相似度，再Top-m；不得将只检索局部子集或近似Top-m的耗时冒充原版完整实现。

允许提出缓存、预计算等纯计算优化，但必须：
1. 不改变Pearson定义、Top-m、Softmax、Value、多尺度和Offset；
2. 与固定官方参考实现对相同输入进行数值对照；
3. 比较Top-m候选索引、相似度、权重和输出；
4. 报告最大误差及是否改变Top-m排序；
5. 未通过等价验收前不得用于正式拟合。

## 11. 禁止事项

本WP11准备阶段禁止：
- 启动真实模型拟合；
- 执行optimizer.step；
- 生成新的Ordinary Val或Cold-Val正式预测结果；
- 读取Final Test任何源荷值或标签；
- 修改R1-A权重、结果或协议；
- 修改GitHub远端、分支、Tag；
- 修改数据划分、Phys数据、ECF/GB标签；
- 将Val或Cold-Val加入记忆库；
- 擅自改变架构、m、Temperature、Periods、Batch或LR候选；
- 因运行时间较长而自动缩小矩阵。

允许读取Train、构建Train-only窗口索引和记忆库，执行合成数据测试、掩码全量索引测试，以及不更新参数的资源Dry-run。

## 12. 正式拟合签发门槛

只有以下项目全部通过并由研究者审阅后，才考虑签发正式拟合：

1. 24,433个L720训练Query索引完整；
2. 首尾时间戳及每个窗口的历史/目标边界正确；
3. 训练Query index与记忆候选index严格一致；
4. 原版掩码逐Query等价，所有重叠候选排除；
5. Train/Val/Cold-Val/Final时间边界正确；
6. 验证每日23:45、H96输出正确；
7. Final Test无访问证据；
8. 训练和检索实现与固定Commit机制一致；
9. 单Batch真实形状Dry-run通过；
10. RTX 3050的显存、RAM和时间预算实测；
11. 36项候选拟合的唯一身份、配置和总成本冻结；
12. R1-A与WP10历史资产未改变；
13. 全部测试通过、哈希清单完整。

最终状态只能是：

`WP11 PREPARATION COMPLETE / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED`

完成后提交审计包，等待研究者单独签发正式拟合许可。
