# WP11-RUN 正式执行协议 V1.0

## 1. 研究目标

在已完成的 WP11 stride=1 监督 Query、Train-only stride=1 Key-Value 记忆库和官方重叠掩码基础上，补齐正式训练执行器。通过真实 Train 数据 Dry-run 验证数据、检索、模型前向/反向及资源路径，随后执行第一批 12 个正式 Fit，判断恢复原版训练样本组织后 RAFT 是否能够形成有效的 H96 预测能力。

本轮不是 R2 消融，不是新架构改进，也不是扩大全部 36 项超参数搜索。

## 2. 本轮状态与条件授权

研究者在本轮对话中明确同意：

> 完成正式 Runner 实现和真实数据 Dry-run 后，进入第一批 12 项正式拟合。

因此，本协议构成**第一批 12 项的有条件执行授权**：

- Dry-run 和所有门槛通过：Codex 自动执行本协议规定的第一批 12 项，无需再次索取同一批次的训练许可。
- 任一关键门槛失败：停止，不得启动任何正式 Fit；提交失败证据和最小修复建议。
- 第一批 12 项完成后：立即停止，提交结果包；不得自动启动第二批或第三批。

本授权仅覆盖 `04_FIRST_BATCH_12_FIT_IDS.csv` 中列出的 12 个 Fit ID，以及训练期间所必需的 Ordinary Val / Cold-Val 检查点评价。

不覆盖：
- `lr=0.001` 和 `lr=0.01` 的其余 24 项；
- R1-B、R2、负对照、Top-m 敏感性；
- Epoch 延长、Batch 改变、Scheduler 改变；
- Final Test；
- 任何增强样本或新模型结构。

### 不得新增不必要的签发基础设施

本轮不要求：
- 新建 Windows 管理员或非管理员账号；
- Ed25519 私钥、公钥或 Grant；
- TrustedWriterSid；
- 复杂 ACL 部署；
- 复用 R1-A 的历史 Grant。

本轮授权以研究者明确指令、此协议文件、固定 12 个 Fit ID 白名单和执行日志共同留痕。Runner 仍必须要求明确的批次参数（例如 `--batch WP11-LR1E4-FIRST12`），并拒绝任何不在白名单内的 Fit ID。不得把此简化解释为允许运行全部 36 项。

## 3. 冻结数据与模型身份

### 3.1 数据

使用 WP8.1/WP11 已核验的统一 `Phys` 目标资产，不得改用 Native 或旧 `label_phys` 文件，也不得再次进行夜间 PV 处理。

- Phys 资产身份：以 `WP11_INPUT_HASHES.csv` 和 WP8.1 审计记录中的实际 SHA256 为准。
- Train：2022-01-01 00:00 至 2022-09-20 23:45，25,248 点。
- Ordinary Val：2022-09-21 至 2022-11-27，68 个 H96 Query。
- Cold-Val：2022-11-28 至 2022-11-30，3 个 H96 Query。
- Final Test：2022-12-01 至 2022-12-31，SEALED；不得读取源荷值或标签。

Phys 的既有处理必须保持不变：夜间 PV 置零，已有白天负 PV 值保留；不得在本轮另行裁剪、置零、平滑或重新归一化。

### 3.2 模型与官方源码

- 官方仓库：`archon159/RAFT`
- 固定 Commit：`bfe2320f5d719d1e2a024330de3410b370bbb2a9`
- 完整 RAFT 架构、Offset、Pearson、Top-m、Softmax、多尺度 `{1,2,4}`、各尺度投影、局部预测分支、拼接预测头全部保持。
- 不改官方上游源码；必要的赤峰适配写在独立 wrapper / runner。
- Uni-Wind、Uni-PV、Uni-Load 分别单通道拟合；Multi 三通道联合拟合。

## 4. 固定训练配置

| 项目 | 固定值 |
|---|---|
| L / H | 720 / 96 |
| Train Query | 24,433，stride=1 |
| Memory Candidate | 24,433，stride=1 |
| Query raw index | 原始 Train 窗口起点 i |
| Batch | 32 |
| drop_last | False |
| 每 Epoch Batch | 764（最后一批 17 条） |
| Epoch | 10，必须完整执行 |
| 每 Fit 更新 | 7,640 |
| Optimizer | Adam，按固定官方实现 |
| Loss | MSE |
| Scheduler | 固定官方 `type1` |
| Top-m | 20 |
| Temperature | 0.1 |
| Periods | `{1,2,4}` |
| Seed | 0、1、2 |
| 本批 LR | 0.0001 |

不增加 AMP、梯度裁剪、weight decay、warmup、额外正则项或其他未预注册训练技巧。不得因指标不佳自动延长 Epoch、改变 Batch 或替换 Scheduler。

### 4.1 学习率调度

严格按 WP11 固定 Commit 审计的 `type1` 逐 Epoch 调度。日志必须同时记录：
- 本 Epoch 实际使用的 LR；
- Epoch 结束后更新的 LR；
- scheduler 调用时点。

不得把 epoch-end 更新后的 LR 错记成本 Epoch 使用的 LR。

## 5. 监督训练 Query 与索引规则

对每个 Train 起点 i：

- 输入：`train[i:i+720]`
- 目标：`train[i+720:i+816]`
- Query raw index：i
- origin：输入最后一个时间戳 `timestamp[i+719]`
- target：`timestamp[i+720]` 至 `timestamp[i+815]`

每 Epoch：
- `shuffle=True`；
- `drop_last=False`；
- 24,433 个 Query 每个恰好出现一次；
- DataLoader 返回的 raw index 必须保留，不得使用 shuffle 后 Batch 序号替代；
- 用 raw index 从预计算的 `train_rt[:, raw_index]` 中提取检索轨迹。

训练 Query 与候选 Key-Value 的起点身份相同。不得把 24,433 个高度重叠窗口描述为独立样本或独立天气事件。

## 6. 检索预计算和计算优化边界

这是正式 Runner 的关键要求。

### 6.1 每 Fit 的检索预计算

对每个 Fit：
1. 使用该模式对应的 Train-only 记忆库；
2. 按原版 Pearson 全候选打分；
3. 按固定官方训练重叠掩码排除候选；
4. Top-m=20；
5. Temperature Softmax；
6. 生成三个 Period 的加权 Value 轨迹；
7. 按原版多尺度投影/模型路径使用。

**Train 的 24,433 条检索轨迹必须在一个 Fit 开始时预计算一次，并在该 Fit 的 10 个 Epoch 中复用。不得每个 Epoch 重新检索。** 这与原版 `prepare_dataset` 先准备检索结果、再进入 Epoch 训练的组织一致，也是 WP11 耗时估计的前提。

Ordinary Val 和 Cold-Val 的检索轨迹也在该 Fit 开始时分别预计算一次，记忆库仍仅为 Train。验证检索只接收历史 Query，不接收未来 96 点目标。

### 6.2 不允许的近似

不得：
- ANN / FAISS 近似检索；
- 局部候选子集；
- 缩短记忆库；
- 用余弦相似度替代 Pearson；
- 先区块 Top-m 再合并；
- 删除重叠屏蔽；
- 重新编号 raw index；
- 用随机检索替代真实检索。

WP11 已通过固定官方 RetrievalTool 数值等价测试。本轮优先复用该实现，不重新设计检索算法。

### 6.3 缓存边界

为与 WP11 预算和当前工程身份保持一致：
- 允许一个 Fit 内跨 10 Epoch 复用检索结果；
- 不在不同 Fit ID 之间复用检索结果；
- 每个 Fit 完成后释放该 Fit 的 Train/Val/Cold 检索缓存、记忆库临时张量和模型；
- 顺序执行，不并行 Fit。

不得擅自新增跨 Fit 缓存优化；若确有必要，先提交独立等价性和身份审计，不纳入本轮。

## 7. 归一化与损失

- 严格使用 WP8.1/WP10 已审计的 Train-only scaler 口径。
- Scaler 只在 Train 拟合；Ordinary Val / Cold-Val 不参与 scaler 拟合。
- Uni：对应目标单独处理。
- Multi：按既有通道归一化方式处理三通道。
- 训练 MSE 在归一化空间计算，Multi 按原实现的三通道整体 MSE 聚合。
- Checkpoint-O/C 选择使用与 WP8.2 既有实现一致的 normalized MSE。
- 同时报告反归一化后的 Wind/PV/Load 物理单位指标。
- 不得另行对 PV 夜间目标加权或修改 Loss。

训练 Loss 的 Epoch 汇总必须按目标元素数加权，不能简单平均 764 个 Batch 的 Batch-mean（最后一个 Batch 只有 17 条）。

## 8. Dry-run：正式拟合前最后验收

### 8.1 真实 Train-only Dry-run（必须）

只读取真实 Train Phys，不加载 Ordinary Val、Cold-Val 的真实目标值，不读取 Final Test。

对四种模式各执行一次：
1. 核验真实 Train 张量形状、时间连续性、NaN/Inf、Phys 目标身份；
2. 使用真实 Train 构建完整 24,433 候选记忆库；
3. 以真实 Train 的 24,433 个 stride=1 Query 预计算完整 Train 检索轨迹；
4. 抽取首端、中部、末端及一个固定随机 Batch；
5. 运行真实数据 forward；
6. 运行真实数据 backward 并检查 Loss、梯度有限且有非零梯度；
7. **严禁 `optimizer.step()`**；
8. Dry-run 前后模型所有参数逐张量完全一致；
9. 不保存正式模型权重或 Checkpoint；
10. 记录检索结果形状、Top-m 有效数量、耗时、RAM、CUDA allocated/reserved 峰值。

Dry-run 只用于工程验收，不得输出或发布真实 Ordinary/Cold-Val 预测，也不得计算正式评价指标。

### 8.2 验证路径合成测试

使用合成 Ordinary（68 Query）和 Cold（3 Query）测试：
- Train-only 检索接口；
- O/C 双 Checkpoint；
- Final Epoch Checkpoint；
- 交叉评价接口；
- 断点恢复和身份核验。

不得为了测试加载真实 Cold-Val 目标。

### 8.3 Dry-run 通过标准

四种模式全部满足：
- 输入/输出维度正确；
- 检索轨迹 shape 正确；
- Loss finite；
- 梯度 finite 且非零；
- 参数 hash/数值 Dry-run 前后完全一致；
- 无 OOM；
- 训练目标与检索 Value 对齐；
- Train-only 数据边界通过；
- Final Test 访问计数为 0。

任一模式失败，第一批正式拟合不得启动。

## 9. 第一批 12 项正式拟合

Dry-run 全部通过后，自动执行 `04_FIRST_BATCH_12_FIT_IDS.csv` 中的全部 12 项。

本批身份：
- LR=0.0001；
- 4 种模式；
- 3 个 Seed；
- 每 Fit 10 Epoch；
- 每 Fit 7,640 次 optimizer update；
- 总计 91,680 次 optimizer update。

**必须按 Fit ID 白名单过滤，不得按注册表前 12 行截取。** 原注册表按 mode/LR/seed 排列，前 12 行并不等于本批。本批必须恰好是 CSV 文件中列出的 12 个 Fit ID。

### 9.1 顺序执行

- 串行运行 12 个 Fit；
- 不并行；
- 每 Fit 完成后写入完成收据、Checkpoint 哈希和指标，再释放资源；
- 不重复运行已完成 Fit；
- 不得覆盖任何历史 Fit 输出。

### 9.2 训练与验证

每个 Epoch：
- 完整遍历 24,433 个 Train Query；
- 764 次 optimizer update；
- 记录 Train Loss；
- Ordinary Val 68 Query，计算 normalized MSE；
- Cold-Val 3 Query，计算 normalized MSE；
- O 按 Ordinary Val MSE 保存；
- C 按 Cold-Val MSE保存；
- Final 保存第 10 Epoch；
- Cold-Val 不参与梯度、LR、Scheduler、早停或训练样本权重。

10 Epoch 必须完整执行；不提前停止，不自动延长。

### 9.3 Checkpoint

每 Fit 保存：
- `checkpoint/O.pt`：Ordinary Val normalized MSE 最优；
- `checkpoint/C.pt`：Cold-Val normalized MSE 最优；
- `checkpoint/final.pt`：Epoch 10。

O/C/Final 分别在 Ordinary Val 和 Cold-Val 上交叉评价。保存每个 Checkpoint 的 Epoch、Fit ID、配置哈希、数据哈希、模型权重哈希、选择域分数和文件 SHA256。

C 的 Cold-Val 分数是同一开发域参与 Epoch 选择后的选择性结果，必须注明偏差；Cold-Val 只有一个连续低温过程，不得称为三个独立寒潮事件或独立测试集。

### 9.4 评价

对每个 Fit 的 O/C/Final × Ordinary/Cold 评价，至少报告：
- MAE、RMSE、MSE、R²；
- Wind/PV/Load 独立指标；
- 每日误差；
- Ramp MAE/RMSE；
- PV 白天/夜间指标；
- ECF-B2 主分层、GB 辅助分层；
- 未知标签状态保留，不强制归为普通日。

所有物理指标在反归一化后计算。Multi 还需报告三个目标的独立指标和既定联合损失。

### 9.5 训练日志

必须输出逐 Step 与逐 Epoch 日志：
- Fit ID、Epoch、Step、raw Query index；
- Batch loss；
- LR（本 Epoch 实际使用）；
- optimizer update count；
- global gradient norm；
- Batch 时间；
- Epoch Train Loss；
- Ordinary Val normalized MSE；
- Cold-Val normalized MSE；
- O/C checkpoint 是否更新及其 Epoch；
- CUDA allocated/reserved；
- CPU RSS；
- 总耗时。

## 10. 资源和异常停止

- 指定解释器：`D:\ProgramData\anaconda\envs\pytorch\python.exe`
- 预期：Python 3.11、PyTorch 2.2.2+cu121、CUDA 可用、RTX 3050 Laptop 4GB。
- 不使用 `conda activate` 作为必要步骤；直接调用指定 `python.exe`。
- 线程数按 WP11 benchmark 的 2 线程配置。
- 单 Fit 串行；不启动并行 DataLoader worker；不并行多个 Fit。
- 每 Fit 结束执行 `del`、`gc.collect()`、`torch.cuda.empty_cache()`，并记录释放前后内存。

WP11 估计：
- Uni：约 4.76 min/Fit 中位，6.59 min/Fit 保守；
- Multi：约 8.05 min/Fit 中位，10.93 min/Fit 保守；
- 第一批 9 Uni + 3 Multi：约 1.12–1.54 h。
这只是基于合成形状检索/前反向的估计，不是实测训练保证。真实 Dry-run 后重新估算。

遇到以下情况立即停止当前批次，不得自动改配置重试：
- OOM；
- NaN/Inf Loss、梯度或预测；
- 时间索引、raw index、Value 对齐错误；
- 数据/配置/源码哈希不匹配；
- Fit ID 重复或不在白名单；
- Checkpoint 写入/恢复身份错误；
- Final Test 访问；
- Train-only scaler / memory bank 边界失败。

若一个 Fit 失败，保留失败日志与已完成 Fit，不得跳过错误后继续剩余 Fit。提交故障证据，待研究者审阅后再恢复。

## 11. 本批结束条件

恰好 12/12 Fit 完成后停止：
- 不启动 LR=0.001；
- 不启动 LR=0.01；
- 不启动 R2；
- 不启动 R1-B 或其他旧矩阵；
- 不读取 Final Test。

提交第一批结果科研审阅 ZIP。第一批结果将用于判断 stride=1 训练修正是否恢复预测能力，而不是宣称 RAFT 已经成功。

## 12. 最终输出状态

成功：
`WP11-RUN FIRST BATCH COMPLETE / 12 OF 12 FITS / SECOND AND THIRD LR BATCHES NOT AUTHORIZED / FINAL TEST SEALED`

Dry-run 失败：
`WP11-RUN BLOCKED AT REAL-DATA DRY-RUN / ZERO FORMAL FITS STARTED / FINAL TEST SEALED`

Fit 中途失败：
`WP11-RUN PARTIAL / FAILED FIT AND COMPLETED FITS DOCUMENTED / NO AUTOMATIC RETRY / FINAL TEST SEALED`
