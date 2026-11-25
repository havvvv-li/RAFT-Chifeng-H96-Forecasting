# WP14 冻结模型与复现审计

验证发行绑定、24 个依赖源码/索引指纹、9 份 Fit 回执及回执绑定的 72 个输出指纹。核验 27 个槽权重，O/C 全部 36 个域端点逐点回放，最大绝对误差 0.00059604503。LAST 18 个域端点以末轮日志 nMSE 复核。20 轮日志全部核验累计更新数和原调度。权重参数前后摘要一致。跨组同 Seed 独立重建共同初值摘要一致，按源码重放 epoch 1 排列摘要一致。源运行无需新增训练。

- 依据 [RAFT ICML 2025 原论文](https://proceedings.mlr.press/v267/han25d.html)，本地固定 Commit bfe2320f5d719d1e2a024330de3410b370bbb2a9。固定 upstream Retrieval.decompose_mg / periodic_batch_corr / retrieve 对应本地 MultiScale.pearson_features / masks / retrieve / aggregate。P4/P2/P1 分别池化、末端中心化、Pearson、Top20 和温度 0.1 Softmax；D4 改为目标功率与 Oracle 天气合法候选百分位的等权排序。Value 末个池化点用来中心化候选未来轨迹，查询最后一点用于模型的输入中心化及最终输出平移，这两处位置不同。
- V1.1.2 的 core.Model.forward 串联功率/历史天气时序编码，最后时刻与平均池化，经 global_mix 得到 12 维历史表示。Oracle 与日历进入共同上下文；预测头各自再接目标专属局部历史表示及三通道联合 Value。B1/B2 RetrievalProjection 在每个尺度线性变换，用目标尺度 logits 形成 3×softmax，其和为 3。整体预测头为目标专属 TCN，属于对原版 concat/linear 预测器的冻结适配。
- 历史编码 9 层 dilated depthwise conv，每层另有点卷积和残差，理论感受野 1023 点。输入长度 720，左侧因果填充；后续用时间均值与历史末端压缩。天气来自冻结小时值 ×4，Oracle 既是 B0/B1/B2 的未来上下文，又是 B2 Wind/PV 的排序输入。日历与历史天气只进入预测上下文。
- 训练 24,433 条 stride=1 Query 和同源 Train bank。查验缓存实际命中的所有候选满足完整窗口无重叠，Train 候选可能位于 Query 之后。Ordinary 68 天、Cold 连续 3 天每天 23:45 的观测包含在 Query 内，目标次日 00:00–23:45。验证 Value 的完整末点严格早于 Query origin。B1/B2 Load 缓存 ID 和权重逐项相同。
- Phys-v1.1-PVnonneg、Train-only scaler、已存 alt≤−3° 的保守夜间掩码、太阳高度角 >0° 的既有有效白天定义分别使用；标签只作事后分层。开发资产截止 11 月 30 日。
- B0/B1/B2 注册参数 28,416；B0 参与前向的结构活跃参数 11,991，B1/B2 的检索投影及 9 个 logits 参与前向。活跃数按结构，B0 的 decoder 检索输入列恒零，未再扣除这些列。
- O/C 独立按各域 normalized MSE 最早最低选取。每个 Fit 的 O/C/LAST 合计有 2–3 份不同权重身份。主要对照保持相同 Seed、槽、域和目标。

证据见 WP14_PREDICTION_REPLAY.csv、CHECKPOINT_EPOCH_AND_TENSOR_IDENTITY.csv、FAIRNESS_INITIALIZATION.csv、VERIFIED_SOURCE_FIT_HASHES.csv。
