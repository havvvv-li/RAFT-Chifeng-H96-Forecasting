# Train 候选与低温过程支持

预注册代理定义为 Train 各天日均气温≤P10（-13.404），相邻阳性日连成事件。Train 263 日，其中 27 日合计 7 个连续段；按同一阈值，候选以 Value 起始日归属。涉及跨午夜的候选可能横跨不同日期，日期数量与重叠连通分量均非独立寒潮样本数。真实 Cold-Val 三天是一个连续过程，ECF/GB 标志没有用于排序或定义支持。

| 域 | 组 | 目标 | 名义加权有效数 | 日期数 | 重叠连通分量 | 相位偏差 15min | 温度事件支持 | Oracle 百分位 |
|---|---|---|---|---|---|---|---|---|
| Cold-Val | B1 | Load | 19.52 | 3.00 | 2.00 | 4.15 | 0.00 | 0.51 |
| Cold-Val | B1 | PV | 19.52 | 3.00 | 2.00 | 4.15 | 0.00 | 0.53 |
| Cold-Val | B1 | Wind | 19.52 | 3.00 | 2.00 | 4.15 | 0.00 | 0.58 |
| Cold-Val | B2 | Load | 19.52 | 3.00 | 2.00 | 4.15 | 0.00 | 0.51 |
| Cold-Val | B2 | PV | 20.00 | 7.00 | 4.33 | 1.57 | 2.33 | 1.00 |
| Cold-Val | B2 | Wind | 19.99 | 1.67 | 1.00 | 16.12 | 0.33 | 0.98 |
| Ordinary Val | B1 | Load | 19.73 | 5.27 | 3.26 | 2.50 | 0.34 | 0.67 |
| Ordinary Val | B1 | PV | 19.73 | 5.27 | 3.26 | 2.50 | 0.34 | 0.73 |
| Ordinary Val | B1 | Wind | 19.73 | 5.27 | 3.26 | 2.50 | 0.34 | 0.56 |
| Ordinary Val | B2 | Load | 19.73 | 5.27 | 3.26 | 2.50 | 0.34 | 0.67 |
| Ordinary Val | B2 | PV | 20.00 | 7.99 | 4.56 | 1.40 | 0.00 | 1.00 |
| Ordinary Val | B2 | Wind | 19.99 | 2.13 | 1.53 | 12.76 | 0.01 | 0.98 |

时间相位是候选 Value 相对 00:00 的环形最短距离。每个 Query 的 20 条候选仍存在重叠价值窗，独立知识支持应优先看连通分量和低温连续段。RETRIEVAL_CONTEXT_PROFILES.csv 记录 3/6/12/24h 温差、历史 24/48/72h 气温、目标期温度和恢复、风速/风向误差及辐照峰值相位。RETRIEVAL_TIME_PHASE_AUDIT.csv 保留候选窗口实际起止时刻。COLD_CANDIDATE_COVERAGE_AND_CONCENTRATION.csv 以上述 P10 低温段及未来气温 RMSE≤0.5 Train SD 作为诊断近邻筛查，区分没有足够近的低温候选、未选中、选中但重合及选中多个互不重合片段。累积冷暴露为低于阈值温差按 15 分钟积分。HIGH_RELATIVE_RANK_ABSOLUTE_TEMP_GAPS.csv 同时列 ≥90 百分位与绝对气温差。TRAIN_SUBSET_SCORE_DECOMPOSITION.csv 给出 12 条 Train-only 锚点的四类评分拆解。固定相位诊断及 target Pearson、target Pearson 百分位软权重、D4 等百分位三种 Ordinary/Cold 统一对照见 D1_D4_SCORE_SENSITIVITY.csv；B2−B1 同时改变功率打分和权重几何，不能解释成单一天气增益。
