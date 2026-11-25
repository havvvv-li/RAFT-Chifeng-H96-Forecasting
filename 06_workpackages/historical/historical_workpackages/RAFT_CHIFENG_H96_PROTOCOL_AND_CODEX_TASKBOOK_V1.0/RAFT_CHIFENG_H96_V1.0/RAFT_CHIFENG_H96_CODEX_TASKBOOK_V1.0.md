# Codex实现任务书：RAFT赤峰H96完整高保真复现与核心消融 V1.0

**版本：** V1.0（工程实现任务书，未授权正式训练）  
**日期：** 2026-11-22  
**对应协议：**《RAFT赤峰H96完整高保真复现与核心消融实验协议V1.0》  
**当前授权：** 只读审计、代码实现、单元测试、合成数据烟雾测试；正式训练NO-GO

## 0. 给Codex的首要指令

你负责实现RAFT在赤峰H96任务上的高保真迁移工程，不负责自行改变研究问题、简化核心架构或选择新的模型方向。

必须先阅读本任务书、对应实验协议，以及工作区中用户提供的共同协议、方向A交接文件和数据/工作包清单。若文件缺失，必须报告缺失，不得假设其内容。

**当前没有正式训练授权。** 不得运行真实数据训练、完整模型拟合、正式R1/R2评价或Final Test读取。只允许源码审计、数据结构只读核验、实现、单元测试、合成数据前向/反向检查和运行命令草拟。

## 1. 固定源码与工作区规则

### 1.1 官方来源

- Repository：`archon159/RAFT`
- Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`
- Commit URL：https://github.com/archon159/RAFT/commit/bfe2320f5d719d1e2a024330de3410b370bbb2a9
- Paper：https://proceedings.mlr.press/v267/han25d.html
- Preprint：https://arxiv.org/abs/2505.04163
- License：MIT，必须保留LICENSE和版权声明。

在本地保存该Commit只读快照，不得对官方仓库执行push、commit、branch、tag、release或其他远端写操作。

### 1.2 工作目录

在用户指定位置新建独立目录，不覆盖已有工程：

```text
RAFT_CHIFENG_H96/
├── docs/
│   ├── RAFT_CHIFENG_H96_PROTOCOL_V1.0.md
│   ├── CODEX_IMPLEMENTATION_TASKBOOK_V1.0.md
│   ├── OFFICIAL_PAPER_CODE_MAPPING.md
│   ├── DEVIATION_REGISTER.md
│   └── DECISION_GATE.md
├── vendor/RAFT_OFFICIAL_COMMIT/
├── src/raft_chifeng/
├── configs/r1_uni/
├── configs/r1_multi/
├── configs/r2_ablation/
├── tests/
├── scripts/
├── reports/
├── manifests/
└── runs/EMPTY_UNTIL_SIGNED/
```

`vendor/RAFT_OFFICIAL_COMMIT/`只读保存原始源码；`src/raft_chifeng/`保存适配实现。不得直接修改官方快照。

## 2. WP0：只读资产与环境审计

检查以下交接文件是否存在：
- `00_COMMON_PROTOCOL.md`
- `01_DIRECTION_A_RAFT_RETRIEVAL_HANDOFF.md`
- `03_SOURCE_AND_WORKPACKAGE_MANIFEST.md`
- 此前双维极端低温交接包（如已提供）。

检查赤峰H96数据源、字段字典、时间索引、Train/Ordinary Val/Cold-Val划分；检查冻结DirectTCN配置、checkpoint、逐点预测和评价脚本；检查Python、PyTorch、NumPy、CUDA、GPU/CPU和磁盘空间。

**禁止：**
- 不得读取、解析或加载2022年12月Final Test行；
- 不得因为全年的Excel/CSV存在就无差别读取所有行；
- 不得修改现有DirectTCN；
- 不得猜测路径、列名、单位或时间索引；
- 不得自动安装/降级可能破坏用户环境的依赖。

交付：
- `reports/WP0_ASSET_AUDIT.md`
- `manifests/ENVIRONMENT.txt`
- `manifests/INPUT_FILE_MANIFEST.csv`
- `reports/MISSING_ASSETS.md`

若交接文件缺失，明确报告；不得伪称已阅读。若关键数据字典或时间索引缺失，暂停依赖该信息的实现。

## 3. WP1：官方RAFT源码冻结与逐项审计

必查文件：
- `README.md`
- `LICENSE`
- `run.py`
- `layers/Retrieval.py`
- `models/RAFT.py`
- `exp/exp_long_term_forecasting.py`
- `data_provider/data_loader.py`
- `utils/tools.py`
- `utils/metrics.py`

建立论文—源码—赤峰实现映射，至少覆盖：

| 机制 | 官方位置 | 赤峰适配位置 | 是否改变算法 |
|---|---|---|---|
| Key-Value窗口 | `prepare_dataset` | 待填 | 否 |
| 多尺度分解 | `decompose_mg` | 待填 | 否 |
| Pearson型相关 | `periodic_batch_corr` | 待填 | 否 |
| Train重叠屏蔽 | `retrieve(train=True)` | 待填 | 否 |
| Top-m/Softmax | `retrieve` | 待填 | 否 |
| Value聚合 | `retrieve` | 待填 | 否 |
| 输入线性分支 | `Model.encoder` | 待填 | 否 |
| 检索尺度投影 | `Model.encoder` | 待填 | 否 |
| 最终融合头 | `Model.encoder` | 待填 | 否 |
| Offset恢复 | `Model.encoder` | 待填 | 否 |
| 训练/checkpoint | `Exp_Long_Term_Forecast.train` | 待填 | 实验管理适配 |

必须核查并登记：
1. `models/RAFT.py`硬编码CUDA；
2. `prepare_dataset(train,valid,test)`预计算Test；
3. 训练循环每个epoch计算Test loss；
4. `assert(seq_len == self.seq_len, channels == self.channels)`未实现两个独立断言；
5. `decompose_mg(remove_offset=False)`的offset堆叠问题；
6. R2单独尺度[2]/[4]不能通过`n_period=1`直接选择；
7. `run.py`固定seed=0，多种子需显式seed参数；
8. `torch.cuda.empty_cache()`设备兼容；
9. `models/RAFT.py`注释中的旧论文链接与README链接不一致。

交付：
- `reports/OFFICIAL_SOURCE_AUDIT.md`
- `docs/OFFICIAL_PAPER_CODE_MAPPING.md`
- `docs/DEVIATION_REGISTER.md`
- `manifests/OFFICIAL_GIT_BLOB_SHA.csv`
- `manifests/OFFICIAL_LOCAL_SHA256.csv`

所有修改均需注明原因、是否改变算法及测试证据。

## 4. WP2：赤峰H96数据适配器

固定数据边界：

| 数据域 | 日期 | 用途 |
|---|---|---|
| Train | 2022-01-01—09-20 | 唯一检索库与训练查询 |
| Ordinary Val | 2022-09-21—11-27 | 每日23:45查询、checkpoint选择 |
| Cold-Val | 2022-11-28—11-30 | 每日23:45开发域评价 |
| Final Test | 2022-12-01—12-31 | 不加载、不解析 |

输入为15分钟风电、光伏、负荷功率。Uni为C=1，Multi为C=3；H=96；L∈{96,192,336,720}。R1不使用天气、低温指标、日历变量或标签。

Train候选Key和未来Value必须完整位于Train：

\[
N_{\mathrm{cand}}=N_{\mathrm{Train}}-L-96+1
\]

Train查询按15分钟步长1构造。Val/Cold-Val查询按每日23:45构造，预测次日00:00—23:45。查询历史输入允许包含起报前已经观测的历史功率，但Val/Cold-Val未来轨迹绝不进入记忆库。

StandardScaler按通道独立拟合，只使用Train功率；Multi三个通道分别拟合。预测输出逆变换到原始功率单位。

交付：
- `src/raft_chifeng/dataset.py`
- `src/raft_chifeng/window_builder.py`
- `src/raft_chifeng/normalization.py`
- `reports/DATA_WINDOW_AUDIT.md`
- `reports/DATA_TIME_BOUNDARY_AUDIT.md`

## 5. WP3：完整RAFT模型迁移

必须保留：
- Key-Value后续真实轨迹；
- 步长1候选；
- 原版多尺度块平均[4,2,1]；
- Offset；
- Pearson型相关；
- 每尺度独立Top-m；
- Softmax权重和温度；
- Value加权聚合；
- `linear_x`；
- 每尺度`retrieval_pred`；
- 多尺度求和；
- 拼接；
- `linear_pred`；
- Offset恢复。

不得替换为TCN、Transformer、MLP、注意力、门控或固定融合。

Uni建立三个独立模型和记忆库。Multi为一个C=3联合模型，三个通道展平计算整体相似度，共享邻居与权重。

缓存必须按L、Uni/Multi和数据划分隔离，并保存Query ID/时间戳、候选ID、Top-m索引、相似度、Softmax权重、聚合Value、源数据哈希、配置哈希和代码版本。

交付：
- `src/raft_chifeng/retrieval.py`
- `src/raft_chifeng/model.py`
- `src/raft_chifeng/cache.py`
- `reports/METHOD_IMPLEMENTATION_AUDIT.md`

## 6. WP4：R1配置与运行入口（只生成，不执行）

初始配置：
- L=96/192/336/720；
- H=96；
- scales=[4,2,1]；
- topm=20；
- temperature=0.1；
- Adam；
- MSE；
- batch=32；
- epochs=10；
- learning_rate=1e-4；
- lradj=type1；
- seeds=[0,42,2025]。

这些是固定Commit源码默认起点，不是赤峰最优值。若偏离，先记录理由、影响和验证计划。

拟合预算：
- Seed 0：4种L ×（Wind-Uni、PV-Uni、Load-Uni、Multi）=16次拟合；
- L96和L720的全部4种配置追加Seed 42、2025，共16次；
- R1总计32次拟合；
- L192/L336暂为单种子探索结果，追加种子须研究者审阅批准。

每epoch仅计算Train loss和Ordinary Val loss；不计算Test loss、不加载Test。10 epochs内按Ordinary Val MSE保存最佳checkpoint；Cold-Val不参与checkpoint选择。

交付：
- `configs/r1_uni/*.yaml`
- `configs/r1_multi/*.yaml`
- `scripts/train_r1.py`
- `scripts/evaluate_r1.py`
- `reports/R1_RUN_MATRIX.md`
- `reports/RUN_COMMANDS_DRAFT.md`

只生成正式命令草案，不得执行。

## 7. WP5：R2消融实现（只生成，不执行）

必须实现：
1. Input-only；
2. Zero-retrieval RAFT（检索输入置零但保留预测头）；
3. Random Retrieval；
4. Shuffled Value；
5. Retrieval-only诊断；
6. Single-scale [1]；
7. Single-scale [2]；
8. Single-scale [4]；
9. No-Offset；
10. No-scale-projection；
11. No-learned-fusion；
12. Top-m∈{1,5,10,20}。

特殊要求：
- Random Retrieval固定随机数并记录每个查询邻居；
- Shuffled Value固定置换Value表，保持Key相似度和排序不变；
- [2]/[4]必须显式尺度选择，不能用`n_period=1`代替；
- No-Offset一致关闭全部相关偏移操作；
- No-scale-projection和No-learned-fusion的数学定义必须先冻结；
- Top-m不与所有其他参数做笛卡尔积。

范围：
- L96：Uni三个目标及Multi进行seed=0核心screening；
- L720：Multi进行关键长历史机制复核；
- Screening后提交结果审阅；
- 追加多种子确认须研究者单独批准。

交付：
- `configs/r2_ablation/*.yaml`
- `src/raft_chifeng/ablation.py`
- `reports/R2_ABLATION_MATRIX.md`
- `reports/R2_PARAMETER_SENSITIVITY_PLAN.md`

## 8. WP6：单元测试和合成数据烟雾测试

只用人工合成小数组或随机张量，不做真实数据正式拟合。

必须完成：
1. 多尺度块平均与手算一致；
2. Offset后每个尺度末端为零；
3. Pearson型相关与NumPy参考一致；
4. Top-m数量正确且Softmax权重和为1；
5. Train屏蔽索引与官方范围一致并通过边界测试；
6. 候选数公式与时间索引核验一致；
7. Uni形状[B,L,1]→[B,96,1]；
8. Multi形状[B,L,3]→[B,96,3]；
9. 缓存ID与Query时间戳一一对应；
10. Offset关闭分支正确运行；
11. [1]/[2]/[4]单尺度均正确运行；
12. 固定seed可重复生成随机邻居；
13. 逆标准化通道顺序正确；
14. Final Test数据加载保护通过。

合成烟雾测试可执行forward和backward检查梯度连通，但不得调用optimizer.step，不得使用真实训练标签更新参数。

交付：
- `tests/`
- `reports/UNIT_TEST_REPORT.md`
- `reports/SYNTHETIC_SMOKE_TEST_REPORT.md`

## 9. WP7：科研审计包

必须形成：
```text
START_HERE.md
AUDIT_REPORT.md
OFFICIAL_PAPER_CODE_MAPPING.md
METHOD_CARD.md
DATA_WINDOW_AUDIT.md
DATA_TIME_BOUNDARY_AUDIT.md
DEVIATION_REGISTER.md
R1_RUN_MATRIX.md
R2_ABLATION_MATRIX.md
RUN_COMMANDS_DRAFT.md
UNIT_TEST_REPORT.md
SYNTHETIC_SMOKE_TEST_REPORT.md
DECISION_GATE.md
ENVIRONMENT.txt
FILE_MANIFEST_SHA256.csv
```

`DECISION_GATE.md`必须说明实现是否验收、剩余问题、是否具备训练条件、正式训练当前仍为NO-GO、Final Test未读取，以及需要研究者批准的事项。

## 10. 执行顺序

1. WP0资产只读审计；
2. WP1官方源码冻结和逐项映射；
3. WP2数据适配器；
4. WP3完整RAFT实现；
5. WP4 R1配置与运行入口；
6. WP5 R2消融实现；
7. WP6单元测试与合成烟雾测试；
8. WP7证据包与决策门。

若WP0发现交接文件、数据字段字典或时间索引缺失，先报告，不得猜测继续。

## 11. 禁止行为

- 不得启动正式训练或真实数据模型拟合；
- 不得访问、加载或解析2022年12月Final Test；
- 不得运行Cold-Val比较来挑选参数；
- 不得将Cold-Val三天视为三个独立事件；
- 不得将Oracle天气加入原版R1；
- 不得改变RAFT核心架构；
- 不得修改既有预测器、标签、数据划分、仓库分支或Tag；
- 不得向GitHub推送、提交或创建分支；
- 不得自行决定追加实验；
- 不得将未运行实验描述为已完成。

## 12. 最终验收与签发

Codex完成WP0—WP7后，提交完整证据包等待研究者审阅。

只有研究者明确签发R1/R2正式训练批准文件后，才可运行真实训练命令。任务书已提供、代码实现完成、单元测试通过或Codex自行判断GO，均不构成训练授权。

**本任务书当前唯一授权：工程准备与测试；正式训练NO-GO；Final Test封存。**
