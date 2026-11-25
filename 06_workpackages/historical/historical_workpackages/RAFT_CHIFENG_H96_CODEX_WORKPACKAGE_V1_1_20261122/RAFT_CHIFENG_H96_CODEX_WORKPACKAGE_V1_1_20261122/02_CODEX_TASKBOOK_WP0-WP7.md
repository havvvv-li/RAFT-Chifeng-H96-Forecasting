# Codex工程任务书：RAFT赤峰H96正式运行前准备 WP0—WP7

**依据：** `01_RAFT_PROTOCOL_V1.1.md`  
**工作目标：** 完整RAFT高保真迁移的正式运行前准备，不启动训练。

---

## WP0｜工作区、数据资产与环境盘点

### 任务
1. 确认当前本地工作区根目录、Git仓库、分支、Commit、未提交改动。
2. 定位赤峰2022风电、光伏、负荷15min数据的正式文件、时间索引、数据清单及哈希。
3. 定位当前Train、Ordinary Val、Cold-Val正式样本索引/manifest。
4. 定位既有ECF与GB标签文件及其冻结版本；只核验身份，不重算。
5. 定位当前H96任务的合法日级起报索引和预测目标索引。
6. 定位已有数据预处理、归一化、功率通道顺序和评价代码。
7. 记录Python、PyTorch、NumPy、CUDA、GPU、驱动及操作系统。
8. 盘点是否已有RAFT源码副本或历史实现。
9. 记录关键文件SHA256。

### 禁止
- 不读取、解码、加载或哈希2022年12月Final Test数据文件；
- 不修改现有H96主预测器；
- 不覆盖现有文件；
- 不推送GitHub。

### 输出
- `WP0_WORKSPACE_INVENTORY.md`
- `WP0_DATA_ASSET_MANIFEST.csv`
- `WP0_ENVIRONMENT_REPORT.md`
- `WP0_SHA256_MANIFEST.csv`
- `WP0_MISSING_INPUTS.md`

---

## WP1｜RAFT论文全文、附录与官方源码审计

### 论文和代码
- 论文：Han et al., “Retrieval Augmented Time Series Forecasting,” ICML 2025, PMLR 267:21774–21797。
- 官方仓库：`https://github.com/archon159/RAFT`
- 当前核验Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`。
- 许可证：MIT（仍需在本地克隆版本再次核验）。

### 任务
1. 阅读论文全文及附录A—G，标记每部分阅读状态。
2. 阅读官方仓库完整代码，至少包括：
   - `models/RAFT.py`
   - `layers/Retrieval.py`
   - `exp/exp_long_term_forecasting.py`
   - `data_provider/data_loader.py`
   - `data_provider/data_factory.py`
   - `run.py`
   - `utils/`相关指标、训练和学习率代码。
3. 记录克隆后的Commit SHA、LICENSE、依赖版本、目录结构和文件哈希。
4. 逐项还原论文公式与源码实现：
   - stride-1候选Key/Value；
   - 训练查询局部重叠屏蔽；
   - 多尺度平均池化{1,2,4}；
   - Query/Key/Value Offset；
   - Pearson相关；
   - Top-m；
   - Softmax温度；
   - Value加权求和；
   - 各尺度检索投影；
   - 输入历史线性预测分支；
   - 最终联合预测头；
   - 末端Offset恢复。
5. 识别论文与源码不一致、README未说明或实现存在歧义的地方。
6. 明确官方代码的Test访问行为：模型构建阶段预计算Test retrieval；训练每个Epoch调用Test验证损失；训练后还执行test。记录各处函数和行号。
7. 确认官方代码的参数默认值和论文调参范围。

### 输出
- `WP1_RAFT_PAPER_AUDIT.md`
- `WP1_OFFICIAL_CODE_AUDIT.md`
- `WP1_PAPER_CODE_TRACEABILITY.csv`
- `WP1_SOURCE_COMMIT_LICENSE.md`
- `WP1_TEST_ACCESS_AUDIT.md`
- `WP1_IMPLEMENTATION_DEVIATIONS.csv`

---

## WP2｜RAFT完整架构映射与Uni/Multi定义

### 任务
1. 绘制完整RAFT数据流图和模块图。
2. 明确RAFT-Uni为风、光、荷三个独立单目标模型。
3. 明确RAFT-Multi为C=3联合输入、跨通道展平计算共享Pearson检索、共享邻居权重、联合Value与联合输出。
4. 对比Uni与Multi的：
   - 输入通道；
   - 检索库；
   - 相似度维度；
   - Key-Value张量形状；
   - 检索邻居；
   - 输出形状；
   - 参数量。
5. 核对`period_num=[16,8,4,2,1]`及`n_period=3`最终对应{4,2,1}，与论文无序集合{1,2,4}等价。
6. 核对官方代码训练重叠屏蔽的精确索引范围，不能只按论文文字推断。
7. 记录原始预测头各层输入输出维度。
8. 对所有实现偏差登记，不得把Uni/Multi自行改造成目标专属检索变体。

### 输出
- `WP2_RAFT_FULL_ARCHITECTURE_MAP.md`
- `WP2_RAFT_ARCHITECTURE_DIAGRAM.*`
- `WP2_UNI_MULTI_CONTRACT.md`
- `WP2_MODULE_TO_SOURCE_MAP.csv`
- `WP2_PARAMETER_PROVENANCE.csv`

---

## WP3｜H96日级查询与stride-1候选库时间索引审计

### 任务
1. 以当前正式数据manifest为依据，构造H96查询样本的时间索引合同：
   - 每个目标日一个查询；
   - 起报为目标日前一日23:45；
   - 查询历史长度L；
   - 预测未来96个15min点。
2. 分别核验L=96、192、336、720时可用的历史支持范围及合法查询数。
3. 单独构造Train候选Key-Value库：
   - Key长度L；
   - Value长度96；
   - 候选窗口沿15min时间轴stride=1；
   - Key与Value必须完整落在Train；
   - 候选不能跨越Train/Ordinary Val/Cold-Val边界。
4. 明确“日级H96 Query”与“15min stride-1 Candidate”是两个不同索引体系。
5. 候选索引必须使用原始绝对时间位置映射，不能把日级Query的局部index直接当作15min候选索引。
6. 训练Query按官方源码重现局部重叠屏蔽；核验其屏蔽范围是围绕查询位置的`2*(L+H)-1`个候选起点，并与论文“Key不与Query重叠”的文字说明并列报告。
7. 对Ordinary Val/Cold-Val Query，候选库只能是Train；不能把验证样本或Cold-Val样本未来功率写入检索库。
8. 对每个L输出候选数量、查询数量、时间边界和合法性摘要。
9. 不读取Final Test文件。

### 输出
- `WP3_H96_QUERY_WINDOW_AUDIT.md`
- `WP3_STRIDE1_CANDIDATE_LIBRARY_AUDIT.md`
- `WP3_QUERY_CANDIDATE_INDEX_CONTRACT.yaml`
- `WP3_WINDOW_AUDIT_BY_L.csv`
- `WP3_TIME_AVAILABILITY_AUDIT.csv`

---

## WP4｜RAFT-Uni/RAFT-Multi数据接口与评价接口设计

### 任务
1. 定义RAFT-Uni：
   - 三个目标分别构建单通道数据；
   - 每个样本输入`[L,1]`；
   - 输出`[96,1]`。
2. 定义RAFT-Multi：
   - 通道顺序`[wind, PV, load]`；
   - 输入`[L,3]`；
   - 输出`[96,3]`。
3. 定义查询样本与检索候选库的独立接口；候选库不依赖验证/测试数据构造。
4. 明确归一化器只能在Train拟合；Uni按目标独立拟合；Multi按三个训练通道拟合。不得使用Val/Cold-Val统计量拟合归一化器。
5. 明确目标日天气、ECF/GB标签和低温特征不进入R1/R2原版输入。
6. 评价接口沿用当前冻结分区；Ordinary Val用于开发调参；Cold-Val只做冻结矩阵的一次性有限确认。
7. 以ECF作为寒冷工况主评价，GB辅助事后评价；不做GB/ECF分层训练或分层验证。
8. 设计逐目标MSE/MAE及Ordinary/Cold分区报告；不得把Cold-Val三天表述为三个独立寒潮事件。

### 输出
- `WP4_UNI_MULTI_DATA_INTERFACE.md`
- `WP4_QUERY_AND_MEMORY_API.yaml`
- `WP4_EVALUATION_PROTOCOL.md`
- `WP4_FEATURE_AND_CHANNEL_ORDER.csv`

---

## WP5｜R1/R2配置冻结草案与训练执行器合规改造

### 任务
1. 根据`06_R1_R2_EXPERIMENT_MATRIX.csv`建立机器可读配置草案。
2. R1覆盖Uni/Multi与L∈{96,192,336,720}。
3. R2覆盖检索、随机检索、Key-Value错配、纯检索、等权聚合、多尺度、Offset、预测头和Top-m。
4. 训练设置以batch32、epochs10为首轮复现基线；逐Epoch记录Train/Ordinary Val损失、学习率、梯度/数值状态、耗时、最佳Checkpoint。
5. 若10Epoch未收敛，输出诊断和单独扩展建议；不得自动增加训练轮数。
6. 保留官方RAFT模型和检索算法；仅允许必要的本地环境兼容、数据接口和评价执行器改造。
7. **必须移除官方训练流程中的Test读取：**
   - 不在`_build_model`中加载Final Test；
   - 不在每个Epoch计算Test loss；
   - 不预计算Final Test retrieval；
   - 不在训练结束自动调用官方test；
   - 不生成任何Final Test指标。
8. 将上述Test访问移除登记为“评估执行器合规改造”，不改变RAFT检索和预测机制。
9. 仅用配置和合成数据验证执行器流程，不进行真实训练。

### 输出
- `WP5_R1_R2_CONFIG_DRAFT.yaml`
- `WP5_TRAINING_RUNNER_AUDIT.md`
- `WP5_FINAL_TEST_ACCESS_REMOVAL.md`
- `WP5_TRAINING_DIAGNOSTICS_SPEC.md`
- `WP5_IMPLEMENTATION_DEVIATIONS.csv`

---

## WP6｜隔离实现与合成数据单元测试

### 前置条件
WP1—WP5的核心架构、数据接口和时间索引合同已完成；如有改变RAFT核心机制的未决问题，暂停并提交研究者审阅。

### 任务
1. 在独立目录/独立本地副本中实现RAFT-Uni和RAFT-Multi适配。
2. 官方源码保持只读原版；修改文件逐项diff记录。
3. 实现H96日级Query、stride-1候选库、Train-only候选和索引映射。
4. 实现原版多尺度、Offset、Pearson、Top-m、Softmax、Value加权及预测头。
5. 实现训练期官方重叠屏蔽的单元测试。
6. 使用合成数据执行：
   - Uni/Multi输入输出shape；
   - 各L与H=96；
   - stride-1候选数量；
   - 候选Key/Value边界；
   - 多尺度分解与恢复；
   - Pearson相似度；
   - Top-m和Softmax权重；
   - Value加权；
   - 预测头维度；
   - 梯度传播；
   - 保存/加载；
   - 固定输入重复运行结果一致；
   - Final Test访问保护测试。
7. 不在真实Train/Val/Cold-Val数据上执行模型拟合、预测或指标计算。

### 输出
- `WP6_RAFT_UNI_MULTI_IMPLEMENTATION.md`
- `WP6_SYNTHETIC_TEST_REPORT.md`
- `WP6_TEST_CASES.csv`
- `WP6_SOURCE_DIFFS/`
- `WP6_IMPLEMENTATION_DEVIATIONS.csv`

---

## WP7｜正式运行前科研审计包与NO-GO验收

### 任务
1. 汇总WP0—WP6全部证据。
2. 形成论文—源码映射、架构图、Uni/Multi接口、H96时间合法性和候选库审计。
3. 汇总所有实现偏差、环境兼容改动、Test读取移除证明。
4. 汇总合成测试和资源预算。
5. 汇总R1/R2正式运行前待审批事项。
6. 生成`NO_TRAINING_ATTESTATION.md`，明确本轮没有真实训练、真实样本预测、Cold-Val模型选择或Final Test访问。
7. 生成SHA256清单和完整ZIP。

### 最终交付
- `START_HERE.md`
- `FINAL_RAFT_METHOD_AUDIT.md`
- `FINAL_H96_INTERFACE_CONTRACT.yaml`
- `FINAL_R1_R2_MATRIX.csv`
- `FINAL_IMPLEMENTATION_DEVIATIONS.csv`
- `FINAL_SYNTHETIC_TEST_REPORT.md`
- `RESOURCE_ESTIMATION.md`
- `RESEARCHER_APPROVAL_ITEMS.md`
- `NO_TRAINING_ATTESTATION.md`
- `SHA256_MANIFEST.txt`
- 完整ZIP。

### 总验收状态
只有全部准备工作通过后，标记：
`PREPARATION COMPLETE / R1-R2 TRAINING NOT AUTHORIZED / DECEMBER FINAL TEST SEALED`
