# WP11-RUN V1.1 Runner 实现审计

- 授权采用 `MANUAL_LAUNCH_REQUIRED`。`run_first12.py` 将真实 Train-only 检查与正式入口设为互斥参数。正式入口核对四模式回执、Runner 和修订包哈希、运行环境及严格有序的 12 个 Fit ID；签发范围由本地 V1.1 工作包记录。
- 每个样本在打乱前后保留实际 Train 起点 `i`，输入为 `[i,i+720)`，目标为 `[i+720,i+816)`。训练与记忆库共用起点域 0–24,432。每轮 763 个完整 Batch 和 1 个 17 条尾 Batch，逐轮核对每个 raw index 恰出现一次。正式路径逐 Batch 记录实际更新，另核对 Adam 状态的 step。
- Train 记忆库使用已验收的 WP11 stride=1 Adapter 和固定 Commit 的官方 `RetrievalTool`。检索使用完整 Train 库及官方重叠屏蔽。每 Fit 缓存三尺度各一个连续轨迹张量，以 raw index 读取；缓存构建位于 Epoch 循环之外。低分辨率尺度去除官方重复的组内点，供既有 WP8.2 RAFT Projection 使用。保留 Offset、Pearson、Top-m、temperature softmax、三尺度与原预测头。
- 68 个 Ordinary Val 和 3 个 Cold-Val 的 Query 沿用每日 23:45。两域检索各构建一次，只传历史输入，使用同一个 Train 库。Cold-Val 的 loss 选择 C；Ordinary Val 的 loss 选择 O；Final 为 Epoch 10。两域均在无梯度路径评价，固定跑满 10 Epoch；使用官方 type1。Epoch Train MSE 依目标元素数加权。
- 正式路径设计为恢复 O/C/Final 后各自做双域评价，生成反归一化物理指标、逐日、Ramp、PV 昼夜、ECF/GB（含未知）和开发域预测。预测存为无损 NPZ，每域日期和每槽真实／预测数组均可单独索引。Final Test 没有数据路径或评价域。
- 任务独立目录保留每步、每轮日志及三个槽位。回执绑定 frozen hashes、四模式验收和环境。重发同一命令时逐项复核完成回执和其输出哈希，可跳过完整任务；遇到未完成、失配或失败目录停止，保留现场。当前恢复粒度为完整 Fit，异常 Fit 需先审阅。
- P2 使用合成输入覆盖调用层。P3 只实测检索全量预计算和抽样前后向，正式 Adam 更新将由研究者启动后记录。

