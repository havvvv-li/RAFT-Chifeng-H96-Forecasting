# RAFT赤峰H96完整高保真复现与核心消融实验协议 V1.0

**版本：** V1.0（研究协议草案，待研究者签发）  
**日期：** 2026-11-22  
**任务：** 赤峰2022风电、光伏、负荷15分钟H96日前整日直接预测  
**范围：** R1完整RAFT迁移复现；R2核心机制消融  
**状态：** 工程准备可开展；正式训练NO-GO；Final Test封存

## 0. 文件用途与效力

本协议约束RAFT官方方法向赤峰H96任务的高保真迁移和核心消融。直接以赤峰为迁移对象，不单独开展R0公开数据集全套复现；但必须完成官方源码冻结、逐项映射、单元测试和合成数据烟雾测试。

本版不授权正式模型拟合。Codex仅可开展只读审计、数据接口准备、代码实现、单元测试、合成数据前向/反向形状检查和运行命令草拟。不得启动真实数据正式训练或读取2022年12月Final Test。

## 1. 研究目标

在赤峰H96任务中完整迁移RAFT原始架构，评价历史Key-Value检索和可学习预测头是否带来独立预测增益，并通过消融确定增益来源。

本阶段只研究历史功率检索增强，不引入天气变量、低温过程特征、目标专属可靠性门控、检索Token或Cross-Attention。

必须回答：
1. 完整RAFT能否在赤峰H96任务中稳定训练和预测？
2. 检索相对同历史长度无检索预测器是否带来增量？
3. RAFT-Uni与RAFT-Multi哪一种更适合赤峰？
4. 多尺度、Offset、Top-m、Value对应关系和预测头分别贡献什么？
5. 历史长度从1天扩展到7.5天是否改变检索收益？

## 2. 已继承的数据事实与边界

### 2.1 数据划分

| 数据域 | 日期 | 天数 | 用途 |
|---|---|---:|---|
| Train | 2022-01-01—09-20 | 263 | 唯一训练集与检索记忆库 |
| Ordinary Val | 2022-09-21—11-27 | 68 | checkpoint选择及常规开发评价 |
| Cold-Val | 2022-11-28—11-30 | 3 | 低温开发域评价 |
| Final Test | 2022-12-01—12-31 | 31 | 严格封存，本协议不读取 |

Cold-Val三天属于同一个连续低温过程，不得表述为三个独立寒潮事件，也不得把288个15分钟点视为288个独立事件样本。既有A3、O4、H1/H2/H3及DirectTCN结果属于开发阶段证据。

### 2.2 H96任务

每个正式查询以目标日前一日23:45为起报时刻，使用截至该时刻已观测的历史功率，一次性直接预测目标日00:00—23:45共96个15分钟点。

L为历史输入长度，H=96为预测长度。L=96/192/336/720分别对应1天/2天/3.5天/7.5天历史。

### 2.3 禁止事项

- 不读取、不解析、不加载2022年12月Final Test；
- 不将Ordinary Val或Cold-Val加入检索记忆库；
- 不修改既有DirectTCN、A3、O4、H1/H2/H3及其checkpoint；
- 不重新计算GB/ECF标签，不生成增强样本；
- 不开展测试时参数适配；
- R1不引入天气、低温指标或Oracle-weather；
- 不修改原始RAFT GitHub仓库、分支或Tag；
- 未经单独签发，不启动正式训练。

## 3. 官方RAFT来源冻结

- 论文：Han et al., *Retrieval-Augmented Forecasting of Time-series (RAFT)*, ICML 2025。
- 论文：https://proceedings.mlr.press/v267/han25d.html
- 预印本：https://arxiv.org/abs/2505.04163
- 仓库：https://github.com/archon159/RAFT
- 固定Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`
- Commit：https://github.com/archon159/RAFT/commit/bfe2320f5d719d1e2a024330de3410b370bbb2a9
- 固定Commit的README声明其为论文官方PyTorch实现；LICENSE为MIT。保留LICENSE及版权声明。

已核验的Git Blob SHA（不是SHA256；Codex仍须本地重算SHA256）：

| 文件 | Git Blob SHA |
|---|---|
| README.md | `617a9f36acac083f6e85eee2814be360be1858fb` |
| LICENSE | `2b5fa1da62aea1ca8d9ed690e865ddaba32dff89` |
| run.py | `2f4474fb79b60884523fbbca5f93b3b078e464d2` |
| layers/Retrieval.py | `02dbafadcc2959d98348fd2db576b0f119045431` |
| models/RAFT.py | `e0a13f0231082cfd0f8d2410dca1641f9a6f4d54` |
| exp/exp_long_term_forecasting.py | `d39aff9ed30793b251fde908fa6666b02981bb5a` |

README参考环境：Python 3.9.13、NumPy 1.24.3、PyTorch 1.10.0、tqdm 4.65.0。实际环境允许兼容调整，但须记录版本差异。

实现身份分为：
- `RAFT-Official-Snapshot`：固定Commit只读快照；
- `RAFT-Chifeng-H96`：独立目录中的数据适配及必要工程修复。

不得将适配版称为逐行原版代码。所有偏差必须登记。

## 4. R1完整RAFT方法定义

### 4.1 Key-Value构造

给定历史长度L、预测长度H=96，按原版步长1构造：
\[
K_i=X[i:i+L],\quad V_i=X[i+L:i+L+H]
\]
候选Key和Value必须完整位于Train。候选数：
\[
N_{\rm cand}=N_{\rm Train}-L-H+1
\]

按263天×96点/天，即Train有25,248点时：

| L | H | 理论Train候选数 |
|---:|---:|---:|
| 96 | 96 | 25,057 |
| 192 | 96 | 24,961 |
| 336 | 96 | 24,817 |
| 720 | 96 | 24,433 |

最终以真实时间索引复核，不得写死数量。

### 4.2 多尺度

官方`n_period=3`对应尺度`[4,2,1]`。每个尺度g执行非重叠g点块平均，再重复展开到原长度。它不是逐层残差分解或小波分解。所有本协议L及H均可被4整除。

### 4.3 Offset

原版对每个尺度的Key、Query和Value执行末端偏移处理；预测端对Query减去最后观测值，最终加回该基准值。R1完整保留。R2 No-Offset必须一致关闭多尺度端点中心化及预测端基准偏移/恢复，不能只关闭Value偏移。

### 4.4 相似度和Top-m

每个尺度将时间维与通道维展平，沿展平特征维均值中心化，再做L2归一化点积，得到Pearson型相关。各尺度独立检索Top-m：
\[
w_i=\operatorname{Softmax}(s_i/\tau),\quad \tau=0.1
\]
对对应Offset处理后的Value加权求和。R1初始采用源码默认`topm=20`、`temperature=0.1`；敏感性留在R2。

### 4.5 完整预测头

必须保留：
1. Query末端偏移处理；
2. `linear_x`当前历史输入预测分支；
3. 每尺度独立`retrieval_pred`线性投影；
4. 多尺度检索表示求和；
5. 当前输入分支与检索分支拼接；
6. `linear_pred`联合映射；
7. 加回Query末端Offset。

R1不得替换为TCN、Transformer、MLP、门控或固定权重融合。

H=96、尺度[4,2,1]时Linear参数量（含bias）：

| L | 参数量 |
|---:|---:|
| 96 | 44,256 |
| 192 | 53,472 |
| 336 | 67,296 |
| 720 | 104,160 |

线性层沿时间维作用并在通道间共享，参数量不随C从1变为3而简单乘3；Codex须实测复核。

## 5. R1两种形式

### 5.1 RAFT-Uni

三个独立模型：
- Wind：C=1；
- PV：C=1；
- Load：C=1。

各自建立记忆库、计算相似度、检索和训练。

### 5.2 RAFT-Multi

输入\(X\in\mathbb R^{L\times3}\)，通道依次为风电、光伏、负荷。按原版将时间与通道展平，计算一个联合相似度，三个目标共享同一组邻居及权重，同时输出\(\hat Y\in\mathbb R^{96\times3}\)。R1不得改成三个目标分别检索。

### 5.3 输入边界

R1只输入历史功率，不使用目标日天气、历史天气、温度、GB/ECF标签、R24/C72或其他低温特征。因此与Oracle-weather DirectTCN输入信息不同，比较时必须披露，不得把差异全部归因于架构。

## 6. 检索与时间协议

### 6.1 Train

Train查询按原版15分钟滚动窗口构造；Key和未来Value均完整位于Train。Train检索保留官方重叠屏蔽策略。

官方逻辑屏蔽候选起点：
\[
j\in[i-(L+H-1),\ i+(L+H-1)]
\]
并裁剪到合法索引范围。它排除与当前查询Key+Value区间相交的候选，但不要求未屏蔽候选都早于当前训练查询。因此这是原版离线全Train记忆库检索，不是逐查询严格时间因果检索。R1忠实保留并如实说明。

### 6.2 Ordinary Val / Cold-Val

查询按每天23:45起报；只从Train记忆库检索；不将任何Val或Cold-Val窗口追加到记忆库。查询历史输入可以包含起报时刻前已观测的历史功率，包括此前Val/Cold-Val日期的观测；目标日未来96点不得进入输入或记忆库。

### 6.3 Final Test

本协议不创建Final Test Dataset对象，不预计算Test缓存，不读取、不解析、不评价12月数据。未来需另行书面授权。

### 6.4 采样差异

Train采用原版15分钟滚动训练查询；正式Ordinary Val/Cold-Val采用每日23:45的H96起报查询。这是任务适配，不等于原论文公开基准的原始验证采样方式，报告必须披露。

## 7. 历史长度与初始配置

| 配置 | L | 历史跨度 | H |
|---|---:|---|---:|
| L96 | 96 | 1天 | 96 |
| L192 | 192 | 2天 | 96 |
| L336 | 336 | 3.5天 | 96 |
| L720 | 720 | 7.5天 | 96 |

L96与L720为主要锚点；L192和L336为中间长度敏感性配置。四种长度均保持完整RAFT结构、尺度[4,2,1]和H=96。每种L都要有相同历史长度的无检索对照。不能把L720 RAFT与L96 DirectTCN直接比较后将全部增益归因于检索。

以固定Commit的`run.py`默认值作为初始迁移配置：

| 参数 | 初始值 |
|---|---|
| `seq_len` | 96/192/336/720 |
| `pred_len` | 96 |
| `n_period` | 3（[4,2,1]） |
| `topm` | 20 |
| `temperature` | 0.1 |
| Optimizer | Adam |
| Loss | MSE |
| Batch | 32 |
| Epoch | 10 |
| Learning rate | 1e-4 |
| LR schedule | `type1`，按官方函数核验 |
| 官方默认seed | 0 |

README环境及`run.py`默认参数是源码起点，不代表赤峰最优值。源码默认`lradj=type1`，Codex须保存逐epoch学习率日志。论文附录配置与源码默认如有差异，须登记；不得声称上述值是赤峰最优参数。

### 7.1 R1拟合预算

- Screening：seed=0，完成4种L ×（3个Uni目标＋1个Multi）=16次拟合；
- Anchor confirmation：L96和L720的全部4种模型配置追加seed=42、2025，共16次；
- 总计32次拟合；
- L192、L336暂为seed=0探索性结果；追加种子须经结果审阅后单独批准。

每个模型训练10 epochs，以Ordinary Val MSE选择最佳checkpoint；不使用Cold-Val选checkpoint，不使用Final Test选参。

## 8. R1对照与评价

### 8.1 对照

1. Persistence；
2. 同历史长度的无检索RAFT预测器；
3. RAFT-Uni；
4. RAFT-Multi；
5. 已冻结DirectTCN（只作为现有H96参照，并注明Oracle-weather输入差异）。

不得修改或重训既有DirectTCN。

### 8.2 指标

优先复用冻结H96评价脚本。至少报告各目标MAE、RMSE、R²、既有nMAE、既有Ramp指标、普通验证逐日误差、Cold-Val逐日和整体误差、PV全天与既有有效白天口径结果，以及完成三种子的配置之均值和标准差。

若既有评价脚本或nMAE/Ramp定义文件缺失，Codex不得自行创造定义，须列入缺失清单等待确认。

训练种子不是独立天气事件；Cold-Val只有一个连续过程。不得把288点当作288个独立寒潮样本；不得只报告最优种子而隐藏其他种子。

## 9. R2核心消融矩阵

所有变体保持数据、窗口、标准化、随机种子、训练预算和评价时刻一致。

### 9.1 检索贡献

| 编号 | 变体 | 目的 |
|---|---|---|
| R2-R0 | 完整RAFT | 基准 |
| R2-R1 | Input-only线性预测器 | 无检索基线 |
| R2-R2 | Zero-retrieval RAFT：检索输入置零但保留预测头 | 控制预测头容量 |
| R2-R3 | Random Retrieval | 检验相似性排序价值 |
| R2-R4 | Shuffled Value | 检验Key-Value对应关系 |
| R2-R5 | Retrieval-only参考 | 检查检索轨迹自身价值 |

Random Retrieval须固定随机数并记录邻居；Shuffled Value固定置换Value表，保持Key相似度和排序逻辑不变。两者不得混为一项。

### 9.2 多尺度

| 编号 | 尺度 |
|---|---|
| R2-M0 | 完整[4,2,1] |
| R2-M1 | 仅[1] |
| R2-M2 | 仅[2] |
| R2-M3 | 仅[4] |

官方`n_period=1`只会选到[1]，不能代表[2]或[4]。Codex须支持显式`period_list`，默认完整RAFT仍为[4,2,1]。

### 9.3 Offset

完整Offset与一致关闭所有相关多尺度Key/Query/Value末端中心化及预测端基准偏移/恢复的No-Offset对照。必须记录具体关闭项并通过单元测试。

### 9.4 预测头

- 完整预测头；
- No-scale-projection：取消每尺度可学习检索投影，采用预先定义的确定性尺度展开；
- No-learned-fusion：保留两分支表示，取消最终可学习拼接投影，使用预先定义的固定融合；
- Input-only；
- Retrieval-only诊断。

所有变体的数学定义和张量形状须在训练前冻结，Codex不得自行选择替代实现。

### 9.5 Top-m

\[
m\in\{1,5,10,20\}
\]
温度先固定0.1。先在L96主要配置单种子筛查；是否扩展到L720及多种子由结果审阅后批准。不得根据Cold-Val挑选Top-m。

### 9.6 R2执行范围

- Screening：seed=0；核心消融优先在L96的RAFT-Uni三个目标和RAFT-Multi开展；
- 长历史复核：L720优先在RAFT-Multi开展完整模型、无检索、随机检索、Value错配和关键Offset/尺度对照；
- Top-m独立成组，不做所有参数笛卡尔积；
- Screening后提交结果审阅；
- 任何追加多种子确认实验须单独批准。

## 10. 关键实现风险

1. **全Train记忆库：** R1忠实保留官方重叠屏蔽。它允许早期Train查询检索时间上较晚但仍属于Train的非重叠候选；必须明确不是逐查询严格因果检索。
2. **Test访问：** 原版每epoch计算Test loss并预计算Test检索结果。迁移版删除这些行为，不创建Final Test对象。这是实验管理修改，不改变预测算法。
3. **连续候选：** R1保留步长1，不去重、不日对齐；记录Top-m来源日期、起始时刻、Value日内相位、权重集中度和Value分歧。日内相位约束仅作后续敏感性。
4. **多变量量纲：** Multi三个通道分别用Train拟合StandardScaler，再按原版联合检索；输出逆变换回原始单位。
5. **天气信息：** R1不使用目标日天气；与Oracle-weather DirectTCN比较须注明输入信息不同。
6. **PV夜间：** 不为PV单独改RAFT；同时报告全天和既有有效白天口径。
7. **缓存：** 按L、Uni/Multi、划分独立缓存，记录源数据哈希、配置哈希、查询索引、候选索引、Top-m、相似度、权重和版本；不得跨配置误用。

## 11. 已发现的源码工程问题

1. `models/RAFT.py`硬编码CUDA设备，改为设备注入；
2. `Model.prepare_dataset()`要求Train/Valid/Test并预计算Test，迁移版只构造Train和Val；
3. `exp_long_term_forecasting.py`每epoch计算Test loss，删除；
4. `assert(seq_len == self.seq_len, channels == self.channels)`拆成两个断言；
5. `decompose_mg(remove_offset=False)`存在offset堆叠问题，修复并测试；
6. R2尺度[2]/[4]需显式尺度列表；
7. `run.py`固定seed=0，多种子需增加显式seed参数，不能仅将`itr=3`当成三个不同种子；
8. `torch.cuda.empty_cache()`做设备兼容；
9. `models/RAFT.py`注释中的旧论文链接与README当前论文链接不一致，登记并以论文/README核验。

所有修改进入`DEVIATION_REGISTER.md`，注明文件、改动、原因、是否改变算法及测试证据。

## 12. 停止条件

- 完整RAFT无法通过数值/形状测试；
- 同历史长度无检索模型与完整RAFT差异无法复核；
- Random Retrieval与真实检索相近；
- Shuffled Value与正确Key-Value配对相近；
- 邻居集中在少数连续日期，实际有效案例数不足；
- 改善仅来自单一随机种子或单日；
- PV全天改善完全由夜间零值驱动；
- 结果依赖Cold-Val反复调参；
- 数据窗口、标准化、缓存索引或评价时刻无法审计。

若无增益，先诊断Key/Value相似性、候选分布、历史长度、输入信息和预测头利用方式，不得直接叠加复杂结构。

## 13. 验收与当前状态

Codex准备工作须完成：固定Commit快照与LICENSE、论文—源码—迁移实现映射、窗口及候选数核验、Uni/Multi维度测试、多尺度/Offset/Pearson/Top-m/Softmax/Value聚合测试、Train屏蔽索引测试、Val/Cold-Val仅检索Train库、Final Test未加载、偏差登记、R1/R2配置和命令草案、SHA256与环境清单。

| 工作 | 状态 |
|---|---|
| 官方版本与许可 | 已核验 |
| R1完整架构 | 已确定 |
| Uni/Multi | 已确定 |
| L96/192/336/720 | 已确定 |
| 原版Train全库检索与重叠屏蔽 | 已确定 |
| R2消融方向 | 已确定 |
| Codex工程实现 | 待执行 |
| 正式训练 | **NO-GO** |
| Final Test | **封存，不读取** |

协议只有在研究者明确签发后才可转为正式实验协议。Codex不得将任务书已提供解释为训练已获批准。
