# RAFT 历史相似检索证据图件工作包 V1.0.1

- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130
- Input main HEAD：d91d0e8265f462bf70c96ff77cffb4f5e2aa35d1
- Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting（Private）/ main
- Status：WORKPACKAGE_ARCHIVED / READY_FOR_CODEX / FIGURES_PENDING
- 展示定位：BEST-EVIDENCE SHOWCASE

## 1. 目标

承接 V1.0，原 V1.0 保持不变。本版使用已归档 WP10、WP14 Layer A、WP15-A 历史开发域证据，制作四张用于研究进展汇报的精选图。

明确区分：
- 主图：允许优先选择表现最好、机制最清楚、视觉最有解释力的真实案例；
- 完整证据：全部已注册目标、日期、对照、负面结果和指标保留在审阅报告与机器可读数据中。

精选案例必须标明实验、目标、日期、数据域、指标口径和来源；不得把单个案例说成总体平均或稳定收益。

## 2. 四张主图

1. HRET-F01：WP10 Uni-PV Query 与 Top-K 历史候选。按完整 Key–Value 时间足迹选择五个低重叠候选；本机原始轨迹资产存在且身份核验通过时增加真实 Query/候选曲线，否则只绘制时间足迹。
2. HRET-F02：WP14 D4-PV 有效白天检索价值。对比 D0、D4、Random、Key-Value mismatch，展示五项指标；突出 2022-11-28 正向案例，同时保留 Cold-Val 三天逐日结果。
3. HRET-F03：WP14 D4-PV 候选支持机制。展示三天参考日期覆盖、窗口重叠、相邻候选和有效邻居，突出 11-28 的较优支持结构。
4. HRET-F04：WP10 Multi 的 Key–Value 迁移差异。PV 高亮，Wind/Load 作为低饱和度参照，展示共享 Key 相似度下不同目标 Value 迁移质量的差异。

WP15-A B2-PV 是另一项独立实验，不作为 WP14 D4 的内部机制证据；只在完整报告中保留，不强制占用主图。

## 3. 文件

- FIGURE_SPEC_V1.0.1.md：四图筛选、展示和解释边界。
- DATA_SOURCE_BINDINGS.csv：源路径、源 SHA256 和筛选条件。
- FIGURE_SELECTION_AND_ACCEPTANCE_CONTRACT_V1.0.1.md：精选规则和验收合同。
- CODEX_EXECUTION_PROMPT.md：一次性执行指令。

## 4. 核心证据

- WP10 Uni-PV / Cold-Val / 2022-11-28 / period=1 / Top-20，按原始 rank 升序、完整 [key_start,value_end) 足迹贪心去重，预期 ranks=1、4、5、9、18。
- WP14 D4-PV Cold-Val daylight 三日聚合：D0/D4 RMSE=219.6475/179.4824，MAE=191.0743/155.0101，intraday corr=0.8911/0.9307，diff corr=0.7265/0.7470，Ramp MAE=23.4821/19.3681。
- D4-PV 逐日 RMSE：11-28 D0/D4=318.98/197.38；11-29=145.61/179.87；11-30=142.47/158.56。11-28 是精选正向案例，但 D4 并非逐日 RMSE 全胜。
- D4-PV 三天 reference dates=8/6/7，mean footprint overlap=0.3164/0.3517/0.3681，adjacent pairs=14/16/14，有效邻居约20。
- WP10 Multi PV weighted Value future correlation=0.9390/0.9294/0.9487；同一 Query 下 Wind/Load 迁移质量不同。

## 5. 授权边界

只允许读取绑定的历史开发域结果，进行确定性筛选、统计复算和绘图；可检查本机已经存在的 NPZ/LFS 资产。

禁止新 Fit、训练、backward、optimizer update、参数更新、新模型 forward、新检索、新 Top-K 搜索/重排、修改冻结实验协议或指标、访问 Final Test、自动下载约 222.6 MB 的 WP14 LFS 对象，或将 retrieval-only Value 结果表述为端到端 H96 预测收益。

Fit=0、training=0、inference=0、retrieval recomputation=0、Final Test access=0。Final Test SEALED。WP17-R1 独立，不是本任务前置条件。

## 6. 输出

脚本：07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/  
测试：09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130_V1_0_1/  
图件：12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/  
回执：10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/  
报告：13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/

归档工作包不代表图件已完成；真实图件仍为 FIGURES_PENDING。
