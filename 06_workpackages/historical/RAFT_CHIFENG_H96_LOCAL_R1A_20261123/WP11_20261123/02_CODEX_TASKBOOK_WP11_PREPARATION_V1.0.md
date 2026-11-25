# Codex工程任务书：WP11步长1训练Query恢复与正式拟合前验收

**任务版本：WP11-PREP V1.0**  
**依据：** `01_WP11_PROTOCOL_V1.0.md`  
**执行位置：** 当前Codex工作窗口、当前RAFT工程工作区  
**授权：** 仅WP11-P0至P8工程准备；正式拟合NO-GO；Final Test SEALED

## 总任务

在现有RAFT赤峰H96工程中，恢复固定官方RAFT训练数据组织：Train监督Query按15分钟步长1构造；每个Query的L点历史后接H=96点目标；训练检索使用与Query同索引的步长1Train记忆库及官方重叠屏蔽。验证仍每天23:45起报一次，H96。完成全量索引、掩码、时间合法性、资源和运行时间验收。

**不得新建Codex窗口、不得另建RAFT工程、不得重做WP0-WP10已经完成的工作。先检查当前工程和WP10交付，再在独立WP11目录增量实现。**

---

## WP11-P0：当前工程与历史资产只读核验

1. 定位当前工程、WP8.2 Runner、WP10 ZIP解压目录、固定官方源码副本。
2. 核对官方Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`。
3. 核对R1-A 48项Fit、12个唯一L720权重、配置和哈希。
4. 核对Phys及开发标签哈希。
5. 核对当前解释器：`D:\\ProgramData\\anaconda\\envs\\pytorch\\python.exe`，PyTorch 2.2.2+cu121，CUDA可用，RTX 3050 Laptop 4GB。
6. 不得修改旧文件、旧配置、旧权重或历史报告。
7. 若当前工作区和WP10资产哈希不一致，列出差异并暂停相关步骤。

交付：
- `WP11_ASSET_REUSE_AUDIT.md`
- `WP11_INPUT_HASHES.csv`

## WP11-P1：官方源码精确映射

逐项阅读固定Commit的：
- `data_provider/data_loader.py`
- `data_provider/data_factory.py`
- `exp/exp_long_term_forecasting.py`
- `layers/Retrieval.py`
- `run.py`
- `utils/tools.py`

输出代码行级映射，至少证明：
1. Dataset `__len__`采用`N-L-H+1`；
2. `__getitem__(index)`使用index作为原始窗口起点；
3. Query历史为`[i,i+L)`；
4. 目标为`[i+L,i+L+H)`；
5. Dataset返回的index被传入RAFT；
6. `prepare_dataset`按同一Dataset顺序构建Key与Value；
7. 训练模式调用`retrieve(..., train=True)`；
8. 官方重叠屏蔽范围和边界裁剪；
9. Train loader `shuffle=True`且`drop_last=False`；
10. type1 Scheduler的实际更新位置。

不得以当前main分支代替固定Commit。不得只复制WP10结论，必须在当前工作区源码逐行核验。

交付：
- `OFFICIAL_STRIDE1_SOURCE_MAP.csv`
- `OFFICIAL_MASK_SOURCE_AUDIT.md`

## WP11-P2：步长1监督训练索引构建

在独立WP11数据索引目录构建Train窗口索引。只读取Train Phys，不读取Final Test。

对L=720、H=96：
- N=25,248；
- i=0...24,432；
- 预期Query=24,433；
- Query历史索引`[i,i+720)`；
- Value目标索引`[i+720,i+816)`；
- 起报时间=`timestamp[i+719]`；
- 目标首点=`timestamp[i+720]`；
- 目标末点=`timestamp[i+815]`。

生成每个窗口的完整索引记录：
`query_id, raw_start_index, input_start, input_end, origin_time, target_start, target_end, split, L, H`。

必须核验：
- i=0首窗口；
- i=24,432末窗口；
- 每个中间窗口时间连续；
- 所有历史和目标均位于Train；
- 无重复index、无缺失index；
- 训练Query的原始起点index与记忆候选index一致；
- 训练Query的起报相位分布。

另行识别每日23:45起报子集，L720应为255个Query，目标日2022-01-09至2022-09-20；证明它是24,433个步长1 Query的严格子集，与R1-A历史每日Query逐项匹配。

同时输出L96/L192/L336的期望数和索引单元测试，但WP11正式拟合仍固定L720。

交付：
- `TRAIN_QUERY_STRIDE1_INDEX_L720.csv`
- `TRAIN_QUERY_PHASE_COUNTS.csv`
- `DAILY_ALIGNED_SUBSET_CROSSWALK.csv`
- `WINDOW_COUNT_AUDIT.csv`
- `WINDOW_INDEX_TEST_REPORT.md`

## WP11-P3：Key-Value记忆库和原版掩码恢复

1. 建立Train-only stride1 Key-Value候选。
2. 候选数必须为24,433。
3. Key、Value与Query使用同一raw start index。
4. 每个Key为L720，Value为紧随其后的96点。
5. 不将验证集或Cold-Val加入记忆库。
6. 不读取Final Test。

逐Query复现固定官方掩码：
- `span=2*(L+H)-1`；
- `start=i-L-H+1`；
- 构造`arange(span)+start`；
- 负索引裁剪为0；
- 大于等于n_train的索引裁剪为n_train-1；
- scatter置为屏蔽；
- similarity填为`-inf`。

L720/H96时应屏蔽候选起点`[i-815,i+815]`（含端点），边界按官方代码裁剪。对24,433个Query全量比较官方实现与新实现的屏蔽布尔矩阵或等价索引集合，必须逐Query完全一致。

测试：
- 首端i=0；
- 左边界过渡；
- 中部；
- 右边界过渡；
- 末端i=24,432；
- 随机抽样；
- 全量24,433 Query。

证明任何与当前Query完整输入+目标足迹重叠的候选均被屏蔽；证明不重叠候选没有被额外屏蔽；证明Top-m=20可用候选始终足够。

**注意：** 该官方规则并非逐训练Query的严格历史截断。训练Query可从完整Train记忆库检索不重叠的后续Train案例。这一行为沿用已批准的原版规则，不得擅自改造成在线因果检索。

交付：
- `MEMORY_BANK_STRIDE1_INDEX.csv`
- `MASK_PARITY_ALL_QUERIES.csv`
- `MASK_BOUNDARY_TESTS.csv`
- `RETRIEVAL_MASK_AUDIT.md`

## WP11-P4：训练/验证时间合法性与相位差异审计

固定数据划分不变：
- Train：01-01—09-20；
- Ordinary Val：09-21—11-27；
- Cold-Val：11-28—11-30；
- Final Test：12-01—12-31 SEALED。

训练：
- stride1 Query，历史和96点目标全部完整位于Train；
- Train记忆库只含Train；
- 训练检索使用官方重叠屏蔽。

Ordinary Val / Cold-Val：
- 每个目标日仅一个Query；
- 起报为前一日23:45，包含23:45观测；
- 输出目标为次日00:00—23:45；
- 检索库只含Train；
- 不将Val或Cold-Val未来目标加入记忆库。

必须生成：
- 每个分区Query数量；
- Query首末时间；
- Train Query起报相位分布（96个15分钟相位）；
- 23:45相位占比；
- 训练相位与验证相位差异说明。

明确披露：训练覆盖全天96个起报相位，正式评价只使用23:45相位。这是本次恢复原版stride1训练后存在的分布差异；不允许隐瞒，也不允许未经批准改成每日stride96。

交付：
- `TIME_LEGALITY_AUDIT.md`
- `SPLIT_QUERY_MANIFEST.csv`
- `TRAIN_EVAL_PHASE_SHIFT.md`

## WP11-P5：单元测试与合成数据验收

至少测试：
1. L/H窗口长度；
2. `N-L-H+1`计数；
3. 首尾窗口；
4. 每个窗口时间连续；
5. Query index与候选index一一对应；
6. 每个Value紧接Key；
7. 全量掩码等价；
8. mask边界裁剪；
9. topm=20有效；
10. Uni/Multi维度；
11. shuffle后index不丢失；
12. drop_last=False尾Batch；
13. 每个Query每Epoch恰好一次；
14. O/C每日评价Query数不变；
15. Final Test数据访问门禁；
16. 权重哈希未变化。

至少对全部24,433个L720索引执行完整索引和掩码测试，不得只做少数随机样本。

交付：
- `WP11_UNIT_TEST_REPORT.md`
- `WP11_TEST_CASES.csv`

## WP11-P6：计算资源与耗时验收

实际硬件：RTX 3050 Laptop GPU，4GB显存；指定Conda Python环境。不得仅使用理论估算。

允许：
- 构建Train-only stride1索引；
- 构建Train-only记忆库；
- 用真实Train数据做只读检索计时；
- 用真实形状的合成数据做完整检索前向计时；
- 用隔离模型副本执行一次forward/backward资源Dry-run，但严禁`optimizer.step()`；
- 对Dry-run前后模型权重做逐张量哈希/数值一致性核验。

禁止：
- 正式Epoch；
- 正式拟合；
- 保存训练Checkpoint；
- Val/Cold-Val正式模型预测；
- Final Test读取。

测量Uni和Multi：
- 原始Key/Value内存；
- 多尺度Key/Value内存；
- NumPy/PyTorch临时内存；
- CPU RAM峰值；
- CUDA allocated/reserved峰值；
- 单Batch检索耗时；
- 单Batch前向/反向耗时；
- 单Epoch764 Batch估时；
- 单Fit 10 Epoch估时；
- 36项候选矩阵总估时；
- 数据构建、验证、Checkpoint IO开销。

必须对实际官方完整Pearson全候选计算路径计时，不得用局部候选或近似检索替代后报告为原版耗时。

可提出预计算/缓存优化，但必须与固定官方实现比较Top-m索引、Pearson分数、Softmax权重和Value输出；未通过数值及Top-m排序等价验收，不得进入拟合Runner。

若估算总耗时过高，提交分阶段备选矩阵及成本，不得擅自缩小任务数。

交付：
- `RESOURCE_AND_RUNTIME_BENCHMARK.md`
- `MEMORY_PROFILE.csv`
- `BATCH_RUNTIME_PROFILE.csv`
- `FIT_MATRIX_RUNTIME_ESTIMATE.csv`

## WP11-P7：正式Runner和候选配置准备（不运行）

准备拟议36项候选：
- LR={1e-4,1e-3,1e-2}；
- 模式={Uni-Wind, Uni-PV, Uni-Load, Multi}；
- Seed={0,1,2}；
- L720/H96；
- stride1监督Query；
- stride1记忆库；
- Batch32/drop_last=False；
- 10 Epoch；
- Adam/MSE/type1；
- m20/temperature0.1/periods{1,2,4}。

要求：
1. 每项Fit有唯一ID；
2. 配置哈希固定；
3. 数据索引哈希固定；
4. 官方Commit身份固定；
5. O/C/Final Checkpoint规则明确；
6. 训练入口保留授权门禁；
7. 默认状态PREPARATION_ONLY；
8. 任何调用真实训练必须因缺少单独签发的WP11 Grant而拒绝。

Ordinary Val按既有O规则选择配置；Cold-Val仅保存C检查点和专项报告，不用于LR选择。Final Test继续SEALED。

交付：
- `WP11_CANDIDATE_TASK_REGISTRY.csv`
- `WP11_CANDIDATE_CONFIGS.yaml`
- `WP11_RUNNER_READINESS.md`
- `WP11_NO_TRAINING_ATTESTATION.md`

## WP11-P8：最终审计包

交付：
- `START_HERE.md`
- `WP11_PROTOCOL_V1.0.md`
- `CODEX_TASKBOOK_WP11_PREPARATION_V1.0.md`
- 全量训练Query索引及相位表
- 记忆库索引
- 全量掩码等价结果
- 时间合法性审计
- 单元测试
- 资源与运行时间报告
- 候选Fit注册表与配置
- `WP11_FINAL_ENGINEERING_REVIEW.md`
- `NO_TRAINING_ATTESTATION.md`
- `SHA256_MANIFEST.txt`
- 完整ZIP

最终状态只能为：
`WP11 PREPARATION COMPLETE / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED`
或
`WP11 PREPARATION BLOCKED / BLOCKERS DOCUMENTED / FORMAL FITTING NOT AUTHORIZED`

---

## 绝对禁止事项

本任务不授权任何正式拟合。禁止R1-B、R2、Epoch延长、超参数寻优、Cold-Val配置选择、Final Test访问、GitHub远端修改、R1-A资产覆盖。Codex完成WP11-P0至P8后必须停止并等待研究者审阅。
