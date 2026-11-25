# RAFT 赤峰 H96 WP11 首批分析包

本包覆盖 lr=0.0001、L720、m20 的四种模式 × 三个 seed。12 项均有完整回执，共 120 个 Epoch、91,680 次优化器更新。完成时间 2026-11-23 18:22:49 UTC+08:00。每项回执及其声明的输出 SHA256 已逐项复核。

## 文件导航

- results/EPOCH_LOG.csv 和 results/TRAIN_STEP_METRICS.csv 用于训练曲线、梯度、type1 学习率与更新次数审计。逐步表保留全部 91,680 行，包含 raw index 的原始逐步日志留在项目目录。
- results/CHECKPOINT_METRICS.csv 和 results/DAILY_METRICS.csv 提供 O/C/Final × 双开发域 × 各目标的总体和逐日结果。归一化 MSE 是各模式联合选择目标，Multi 行中会重复出现。其他分数按目标计算。
- results/ECF_GB_STRATIFIED_RESULTS.csv 及 RAMP_AND_PV_DAY_NIGHT_RESULTS.csv 用于事件分层、Ramp 和 PV 昼夜分析。
- comparisons/PAIRED_R1A_AND_LAG96_RESULTS.csv 按模式、seed、Checkpoint 槽位、验证域、目标对齐。comparisons/wp9/ 有确定性 lag96 的逐日结果与 R1-A 历史对照。
- development_predictions/ 包含 12 个正式开发域预测 NPZ。含真实开发域目标和预测轨迹，仅在允许分享该开发数据时上传。数组形状为 [天,96,通道]，目标日 00:00–23:45；单目标 1 通道，Multi 按 Wind/PV/Load 排列。键为 O、C 或 final 加域 ordinary 或 cold 再加 pred 或 true，如 O_ordinary_pred。日期为 ordinary_dates / cold_dates。可用 NumPy 的 allow_pickle=False 加载；实际封存测试缺席。
- audit/VERIFIED_FIT_RECEIPTS.csv 为本次完整性复核。首项在完成更新后发生检查点版本元数据错误，经零新增更新恢复并补交叉评价。其检索单独耗时与完整进程内存峰值缺失，保留空值。

包内无模型权重、Train 功率原始文件和 Final Test。Final Test 没有作为分析来源。准备期 Dry-run 的边界记录与正式批次的开发域预测是不同执行阶段。

## 可直接交给 ChatGPT 的分析任务

1. 先核对 12 项身份、10 Epoch、每项 7,640 更新，以及首项恢复记录。依据 Train 与 Ordinary 曲线定位收益变缓、过拟合及 seed 稳定性，Cold 只描述已有开发结果。
2. 按目标、域和 Checkpoint 分析相对 R1-A 与 lag96 的 MAE、RMSE、R²、Ramp 和逐日胜负。种子用均值及样本标准差，lag96 只计一个确定性基线。
3. 对比 Uni/Multi，检查 PV 昼夜、峰谷、系统偏差、日内变化和 Cold 三天逐日表现。Cold 三天属于同一连续过程；C 分数受同域选择影响。
4. 逐条区分观察、推断和待验证假设。R1-A 与 WP11 同时改变了训练 Query 覆盖及更新次数，差异不能单独归因于其中一项。当前只有 lr=0.0001 的结果。
