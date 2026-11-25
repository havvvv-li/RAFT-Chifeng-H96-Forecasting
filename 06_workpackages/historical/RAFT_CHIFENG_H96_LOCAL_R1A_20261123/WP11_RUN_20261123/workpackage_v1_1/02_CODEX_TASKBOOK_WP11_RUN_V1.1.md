# Codex 任务书：WP11-RUN 执行器实现、真实 Train Dry-run 与第一批 12 项正式拟合

**任务版本：** WP11-RUN V1.0  
**唯一依据：** `01_WP11_RUN_PROTOCOL_V1.0.md` + 已验收 `WP11_20261123.zip`  
**执行位置：** 当前 Codex 工作窗口、当前 RAFT 工程目录  
**本轮授权：** Runner 实现 + Train-only 真实 Dry-run + 条件通过后第一批 12 Fit  
**Final Test：** SEALED

## 给 Codex 的总指令

请在**当前 Codex 工作窗口和当前工程**继续，不要新建 Codex 窗口、不要新建仓库、不要另建 RAFT 工程。先读取本任务书全部文件和原始 WP11 工作包，再增量实现。

本轮不是再次审计 WP11 的索引/掩码，也不是重做 R1-A。WP11 的 24,433 个 stride=1 Train Query、24,433 个 Train Key-Value 候选、596,971,489 个 Query–候选掩码组合全量等价审计、固定官方源码映射和 RTX 3050 合成基准均视为已验收资产。只在实际哈希不匹配或发现实质性错误时暂停并报告。

**条件执行授权：** 研究者已明确批准在真实 Train-only Dry-run 通过后，由研究者执行 `04_FIRST_BATCH_12_FIT_IDS.csv` 的 12 个正式 Fit。所有门槛通过后，不要再等待同一批次的重复签字；交付这 12 项的启动命令并停止。门槛失败则零 Fit 启动并停止。

---

## P0：接收与核验 WP11 已验收资产

1. 定位 `WP11_20261123.zip` 和其解压目录。
2. 核验 ZIP SHA256：`ecf9c87e396ae30db2c881c8d3658109605e9d91e7f9e57a9d234f2598ab1786`。
3. 核验以下文件 SHA256：
   - 候选配置 `6a4a97880cf46eccc3c933dbe810f6fbe16d7bc838e5585629e7084485289c31`
   - Fit 注册表 `b5fddb07937aefaf15ed64e378bdc9a7834ecb3dc38e0844e96bed6704369d0e`
   - Train Query 索引 `a6ed5b5118eab61175e56e84a8bbf0935c6df311a8b1732e7af8358bf1d39f22`
   - Memory 索引 `882669ad769e7a911cef7aba5489940d4173ddf2db96d371e1789325adc448ce`
   - `wp11_runner.py` `38be7b954673cffd0e3d40ab3e2b32c1c7aebb9a1448bbd2c48b982a20960bd0`
4. 核对固定上游 Commit `bfe2320f5d719d1e2a024330de3410b370bbb2a9` 及 Retrieval.py SHA256。
5. 核对 WP8.1 Phys、Train-only scaler、ECF-B2/GB 标签的冻结身份。
6. 不覆盖 WP8.2、R1-A、WP9、WP10、WP11 原始资产。
7. 在当前工程下建立独立输出目录：`WP11_RUN_20261123`（若已存在，先盘点，不得覆盖）。

若任何关键哈希不符，停止相关执行并报告；不要自动重建、改写或“修复”冻结资产。

## P1：正式 Runner 实现

在现有 `wp11_runner.py` / WP8.2 Runner 的基础上实现 WP11 专用正式执行入口。保留原版模型结构和固定检索实现，不修改上游官方源码。

必须实现：

1. Train-only Phys 加载及 Train-only scaler；
2. L720/H96 stride=1 Dataset，返回原始窗口起点 raw index；
3. Batch 32、shuffle=True、drop_last=False；
4. 训练 Query raw index 与预计算检索轨迹的索引对齐；
5. Train-only stride=1 Key-Value bank；
6. 原版训练重叠 mask；
7. Train retrieval 24,433 Query 的批量预计算；
8. Ordinary Val 68 Query 的 Train-only 检索预计算；
9. Cold-Val 3 Query 的 Train-only 检索预计算；
10. 不创建、不传入、不调用 Test split；
11. Uni 三个单目标模式和 Multi 三通道模式；
12. 每 Fit 检索结果只预计算一次，并在 10 Epoch 内复用；
13. O/C/Final 三槽 Checkpoint；
14. 逐 Step、逐 Epoch 日志；
15. 断点恢复、Fit 身份校验、输出原子写入；
16. 串行执行与每 Fit 资源释放；
17. 第一批 12 Fit ID 白名单。

### 必须重点核对的训练调用逻辑

- Dataset 返回 `(raw_index, x, y)`。
- DataLoader shuffle 后，`raw_index` 随 Batch 一起返回。
- 训练检索输出按原始顺序保存，训练 Batch 用 `raw_index` 取回对应检索轨迹。
- 不得使用 shuffled batch position、每日 Query 编号或重新编号的 index。
- 每 Epoch 所有 24,433 个 raw index 恰好一次。
- 764 次 optimizer update，最后 Batch 17 条。
- Train 检索预计算不得每 Epoch 重做；每 Fit 一次。
- Ordinary/Cold 检索只用历史 Query 与 Train memory，不把未来 96 点目标传给 RetrievalTool。
- Cold-Val 的真实目标只在正式 Epoch 评价/Checkpoint-C 时用于计算 loss，不参与梯度和训练。

### 原版实现保护

- 使用固定 Commit 的 RAFT / RetrievalTool。
- 不改 Pearson、Top-m、Softmax、Offset、多尺度、Projection、预测头。
- 不增加 AMP、梯度裁剪、weight decay、warmup、外生特征或低温门控。
- 不改变 MSE 聚合方式。
- 不改变官方 type1 Scheduler。
- 不允许 ANN 或候选子集。
- 若必须做 API 适配，放在外层 Adapter，登记偏差并验证数值等价。

## P2：训练与评价代码验收

在合成数据上完成：
- Uni/Multi 前向与反向；
- raw index shuffle 对齐；
- 24,433 Query 全覆盖；
- tail batch=17；
- 每 Fit 7,640 更新；
- Train retrieval 一次预计算、10 Epoch 复用；
- O/C/Final 三槽独立保存；
- O/C/Final 交叉评价；
- resume 后不重复已完成 Fit；
- 12 Fit 白名单拒绝其余 24 Fit；
- Test split 访问门禁；
- 权重/配置/数据身份校验。

所有测试必须留下测试日志和 SHA256。不得只报告“运行成功”。

## P3：真实 Train-only Dry-run（不更新参数）

按协议第 8 节执行。四种模式各一轮真实 Train-only Dry-run，要求：

1. 只加载真实 Train Phys；
2. 使用真实 Train 构建 24,433 个候选；
3. 对 24,433 个真实 Train Query 完整执行一次官方全候选检索预计算；
4. 检查首、中、末及固定随机 Batch 的 raw index 对齐；
5. 对真实 Train Batch 执行 forward/backward；
6. 不调用 `optimizer.step()`；
7. 不保存正式模型 Checkpoint；
8. 前后模型参数逐张量相同；
9. 不读取 Ordinary Val/Cold-Val 的真实目标值，不产生真实验证预测；
10. Final Test 访问计数必须为 0。

Dry-run 输出只能是工程诊断（shape、finite、gradient、耗时、内存、哈希），不得计算或发布预测指标。

若四种模式任何一项失败，停止，正式 Fit 数必须为 0。

## P4：第一批 12 项正式拟合（条件通过后执行）

Dry-run 全部通过后，**由研究者在本地手动执行** `04_FIRST_BATCH_12_FIT_IDS.csv` 中的 12 项。

筛选必须按 Fit ID 白名单或 `lr == 0.0001` 与明确模式/Seed 联合核对，不能直接取原注册表前 12 行。

每个模式三个 Seed，四种模式全部包含。按 Fit 串行执行，禁止并行。

每 Fit：
- 10 Epoch；
- 24,433 Train Query / Epoch；
- 764 Batch / Epoch；
- 7,640 optimizer updates；
- 每 Fit 预计算 Train/Ordinary/Cold retrieval 一次；
- 每 Epoch 评估 Ordinary Val 与 Cold-Val；
- O 按 Ordinary normalized MSE 保存；
- C 按 Cold normalized MSE 保存；
- Final 保存 Epoch 10；
- O/C/Final 分别在 Ordinary 和 Cold 交叉评价；
- 物理单位指标和逐日结果齐全。

如果一个 Fit 出现 OOM、NaN/Inf、索引错位、哈希变化、Checkpoint 错误或 Final Test 访问，停止整批；保留已完成 Fit，不自动跳过或改参重试。

**第一批 12 项完成后必须停止。** 不得启动另外两个 LR 组、R2、R1-B 或 Final Test。

## P5：运行环境与命令

指定解释器：
`D:\ProgramData\anaconda\envs\pytorch\python.exe`

预期环境：Python 3.10.18 / PyTorch 2.2.2+cu121 / CUDA 可用 / RTX 3050 Laptop 4GB。

- 直接调用上述 python.exe，不要求 `conda activate`。
- 不允许静默切换 CPU。
- CUDA 不可用时停止。
- 串行运行，不并行 Fit。
- CPU 线程数沿用 WP11 实测配置（2）。
- 每 Fit 结束释放缓存和显存。
- 不增加 Windows 用户、Ed25519、TrustedWriterSid 或复杂 ACL 依赖。

请提供一个明确的本地执行命令并在日志中记录实际命令。Codex 不运行 P4。交付唯一、无占位符的 PowerShell 命令，等待研究者执行。

## P6：交付和停止

输出目录建议：
`WP11_RUN_20261123/`

至少交付：
- `START_HERE.md`
- `WP11_RUN_PROTOCOL_V1.0.md`
- `WP11_RUNNER_IMPLEMENTATION_AUDIT.md`
- `REAL_TRAIN_DRYRUN_REPORT.md`
- `DRYRUN_MODE_RESULTS.csv`
- `TRAIN_RETRIEVAL_PRECOMPUTE_PROFILE.csv`
- `WP11_FIRST_BATCH_12_FIT_RESULTS.csv`
- `TRAIN_STEP_LOG.csv`
- `EPOCH_LOG.csv`
- `CHECKPOINT_METRICS.csv`
- `DAILY_METRICS.csv`
- `PREDICTIONS_ORDINARY.csv` 或无损压缩格式
- `PREDICTIONS_COLD.csv` 或无损压缩格式
- `R1A_VS_WP11_STRIDE1_COMPARISON.md`
- `LAG96_BASELINE_COMPARISON.md`
- `ECF_GB_STRATIFIED_RESULTS.csv`
- `RAMP_AND_PV_DAY_NIGHT_RESULTS.csv`
- `RESOURCE_AND_RUNTIME_ACTUAL.csv`
- `FAILED_OR_SKIPPED_TASKS.csv`
- `FINAL_TEST_ZERO_ACCESS_ATTESTATION.md`
- `SHA256_MANIFEST.txt`
- 完整 ZIP

最终报告必须明确：
- 12/12 是否完成；
- 每项 7,640 更新是否准确；
- 实际总耗时；
- 是否出现 OOM/NaN；
- 训练是否持续下降；
- O/C Checkpoint 的 Epoch；
- 三个目标和 Multi 的预测指标；
- 相对 R1-A 与 lag96 的改善/退化；
- Cold-Val 单一连续过程的解释边界。

---

## Codex 完成后的停止规则

- 若 Dry-run 通过：Codex 提供启动命令后停止。用户启动的批次在完成 12 项后停止。
- 若 Dry-run 失败：零 Fit 启动，提交故障证据。
- 若运行中断：记录完成/失败 Fit ID、权重哈希、最后完整 Epoch、可恢复状态；不得自动扩展到其他 LR。
- 不得访问 Final Test。

V1.1 执行方式为 MANUAL_LAUNCH_REQUIRED。Codex 仅办理 P0–P3，不调用正式入口。
