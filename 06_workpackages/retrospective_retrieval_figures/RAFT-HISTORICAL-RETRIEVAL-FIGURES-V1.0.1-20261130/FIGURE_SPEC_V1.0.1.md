# HRET-F01–F04 科研汇报精选图规范 V1.0.1

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130  
Input baseline：main / d91d0e8265f462bf70c96ff77cffb4f5e2aa35d1  
展示类型：BEST-EVIDENCE SHOWCASE  
适用全局规范：00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md

## 总体原则

本工作包是从真实已归档开发域证据中挑选最有解释力的案例，用于阶段汇报。允许优先展示正向案例、最佳日期或清晰机制响应；不要求每张主图完整覆盖所有目标和实验臂。

精选必须可追溯：图中或图注标注实验身份、目标、日期、域、指标口径和来源；完整数据与不利结果保留在审阅报告/机器可读表。精选案例不得冒充总体性能、均值或跨事件结论。

Cold-Val 2022-11-28 至 2022-11-30 是一个连续低温过程，不是三个独立寒潮事件。当前 HRET 检索诊断无 Seed 维度；不得人为添加 Seed，也不得混入 WP15-B/WP17-CPA 预测结果。

图面简洁清楚。PV 为主强调对象；Wind/Load 仅在具有解释价值时作为低饱和度参照，不为三目标齐全强制绘制效果差或无归档结果的分面。

## HRET-F01：Query 与低重叠 Top-K 历史样本

科研问题：Top-20 是否由多个不同历史片段构成？候选时间窗是否高度重叠？

数据源：WP10 RETRIEVAL_CASES.csv；可选本机已存在的原始 NPZ/逐点资产。

固定筛选：mode=Uni-PV；domain=Cold-Val；Query date=2022-11-28；period=1；rank=1..20。

候选选择：
1. 原始 rank 升序。
2. 以完整候选足迹 [key_start,value_end) 为占用区间，采用 rank-first 贪心策略选择与已选区间完全不重叠的候选。
3. 预期 ranks=1、4、5、9、18；实际源数据不一致时按真实结果绘制并报告，不硬编码强制生成预期。
4. 五个对象是非重叠历史时间窗，不等于五个独立天气事件。

主面板：Top-20 淡色显示；五个候选高亮；Key 和 Value 时间窗分别标示；保留原始 rank。

可选轨迹面板：仅当本机已有原始 Query/Key/Value 轨迹资产且文件身份、SHA256、数组映射和时间轴核验通过时，绘制真实曲线。若资产不存在或不能映射，F01 仍按时间足迹完成；不得伪造曲线、插值补齐或自动下载 WP14 LFS。

## HRET-F02：D4-PV 检索-only 正向价值案例

科研问题：加入目标专属 Power + future Oracle Weather 的 D4 检索视角后，PV 历史 Value 迁移质量是否改善？

数据源：WP14 RETRIEVAL_VIEW_RESULTS.csv（D0/D4）、RETRIEVAL_NEGATIVE_CONTROLS.csv（NC1/NC2）；可选本机已有 Top-K Value 逐点资产。

固定筛选：Cold-Val；target=PV；segment=daylight；k=20；三日聚合，共 109 daylight points（以源记录核验为准）。

三日聚合值：

| View | RMSE | MAE | Intraday corr | Diff corr | Ramp MAE |
|---|---:|---:|---:|---:|---:|
| D0 | 219.6475 | 191.0743 | 0.8911 | 0.7265 | 23.4821 |
| D4 | 179.4824 | 155.0101 | 0.9307 | 0.7470 | 19.3681 |
| NC1 Random | 339.1672 | 269.2806 | -0.2929 | -0.1785 | 34.1915 |
| NC2 Key-Value mismatch | 388.4456 | 301.1454 | -0.4985 | -0.6176 | 42.0867 |

最佳案例展示：2022-11-28 为优先正向展示日，D0/D4 daylight RMSE=318.98/197.38。同图或紧凑附表保留三日逐日 D0/D4 RMSE：11-28=318.98/197.38；11-29=145.61/179.87；11-30=142.47/158.56。不得隐去 11-29、11-30 的 RMSE 反向结果。若本机已有合法逐点 Value 资产，可增加 Actual Value vs D0/D4/NC1/NC2 曲线；否则仅画指标图。

图注边界：这是 retrieval-only 加权历史 Value 离线评价，不是端到端 H96 模型预测指标。D4 使用 future Oracle Weather 条件，不能表述为无需未来天气信息的实际在线预测收益。

## HRET-F03：D4-PV 候选支持与多样性机制

科研问题：D4-PV Top-K 支持是否覆盖多个不同历史日期，是否避免大量候选集中于同一历史片段？

数据源：WP14 RETRIEVAL_SUPPORT_DIVERSITY.csv。固定筛选：Cold-Val；view=D4；target=PV；k=20；日期 2022-11-28、11-29、11-30。

| Query date | Reference dates | Mean footprint overlap | Adjacent pairs | Effective neighbors |
|---|---:|---:|---:|---:|
| 2022-11-28 | 8 | 0.3164 | 14 | 19.9963 |
| 2022-11-29 | 6 | 0.3517 | 16 | 19.9991 |
| 2022-11-30 | 7 | 0.3681 | 14 | 19.9976 |

建议两个小面板：参考日期数/窗口重叠；相邻候选数/有效邻居。突出 11-28 的参考日期覆盖较多、平均重叠较低，并与 F02 正向案例对应；其余两天保留。

D4-Wind 高重叠与动态质量短板、Load 无 D4 归档行，写入报告，不强制进入主图。WP15-A B2-PV 不是 D4，不进入本图机制链，只在报告中作为独立辅助证据记录。

## HRET-F04：共享 Key 相似度下的目标 Value 迁移差异

科研问题：共享 Key 排序是否意味着 Wind/PV/Load 的未来 Value 都同样可迁移？

数据源：WP10 RETRIEVAL_VALUE_TRACKING.csv。固定筛选：mode=Multi；domain=Cold-Val；period=1；日期 2022-11-28、11-29、11-30；channel=Wind/PV/Load。

绘图：
- 主面板：日期 × 目标 weighted_value_future_corr，PV 高亮，Wind/Load 低饱和度参照。
- 第二面板：neighbor_value_dispersion_norm，说明候选 Value 分歧；不得称为预测置信区间。
- 第三面板：key_score_vs_future_corr 或原始 Key score 与 Value future correlation 散点；标注日期/目标。
- 保留全部 9 条目标-日期记录。
- 可重点标注 11-30 PV weighted Value future corr=0.9487 与 Wind=-0.6410。

WP10 Multi 与 WP14 D4 是不同实验视角。F04 不能归因于 D4。
