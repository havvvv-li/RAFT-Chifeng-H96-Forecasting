# HRET V1.1.0 六图精选规则与验收合同

## 1. 版本与证据原则

- V1.0.1保持原样，作为已完成历史版本。
- V1.1.0只新增图件、绘图脚本、验收和审阅报告，不改动任何源实验结果。
- 允许精选11-28 PV正向案例用于进展汇报；必须在图内/图注标明精选身份，保留11-29/30反向结果及Wind边界证据。
- 不得虚构Seed。WP10/WP14检索诊断没有Seed维度。
- 不得把检索-only历史Value离线评价称为端到端H96预测收益。

## 2. 六图验收

1. F01 Top-20筛选行数20，rank-first完整足迹非重叠选择与V1.0.1一致（预期1/4/5/9/18）；双层时间轴映射准确。
2. F02 D0/D4/NC1/NC2五指标数值准确；误差与相关性方向清楚；三日D0/D4 RMSE均保留，不能只画11-28。
3. F03 三日支持数据一致；有效邻居约20作为注释，不夸大其区分度；热力图色彩归一化规则清楚。
4. F04 9条WP10 Multi记录全部保留；pearson_mean与weighted_value_future_corr字段正确；散点不是预计算相关系数柱状图；两张热力图数值准确。
5. F05 NPZ路径、SHA、成员名、shape、dtype通过核验；候选rank映射正确；任何真实目标曲线均需同日期、同目标、同96点时间轴和同一逆归一化映射；缺少映射时只画候选轨迹，图注说明不是预测。
6. F06 PV/Wind候选级时间足迹只有在LFS本机缓存与行映射核验通过时绘制；否则用已核验汇总点图；PV/Wind指标不得跨实验拼接。
7. 六张PNG均可解码且300 dpi；SVG均可解析；中文字体无乱码；图注在图下方；所有图中文字中文。
8. 六张图的主要图形不得全部或主要使用柱状图；图型需按规范分别实现。
9. FIGURE_MANIFEST.csv记录图ID、源Commit、源SHA、日期、目标、数据域、图型、脚本、PNG/SVG路径及SHA、Seed（无则N/A）、精选理由。
10. SOURCE_SHA_AUDIT.json、RAW_ASSET_AUDIT.md、FIGURE_RUN_RECEIPT.json、SYNTHETIC_ACCEPTANCE.json和审阅报告齐全。
11. V1.0.1原图、原报告、源CSV/NPZ/LFS不修改；无自动LFS下载。
12. Fit=0、training=0、forward=0、backward=0、optimizer update=0、retrieval recomputation=0、Top-K search/reorder=0、Final Test access=0；Final Test SEALED。

## 3. 输出目录

脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
测试：09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130_V1_1_0/
图件：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
回执：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/
报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_1_0/

## 4. 视觉验收

- 所有图内标题、图例、坐标轴、注释、图注中文化；必要缩写保留。
- 图注统一位于整图最下方。
- F01/F06为时间足迹类，但视觉目的不同；F02点线/哑铃；F03热力图；F04热力图+散点；F05多轨迹折线/候选分布带。
- 颜色语义在六图中一致；PV强调色、Wind边界色、未选候选浅灰、真实曲线深色。
- 不使用平滑曲线掩盖真实轨迹；不插值补缺失点；不以装饰图标代替信息。
