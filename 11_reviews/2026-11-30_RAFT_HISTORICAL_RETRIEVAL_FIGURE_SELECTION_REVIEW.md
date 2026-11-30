# RAFT 历史相似检索图件：正向案例选择与机制证据复核

- 日期：2026-11-30
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130
- 输入 main HEAD：5cc4c07c65b7f4e656fd1b278af12987014a574a
- 项目：RAFT-Chifeng-H96；Private/main
- 状态：EVIDENCE_RECHECKED / FIGURE_REVISION_RECOMMENDED / USER_CONFIRMATION_PENDING
- 审阅角色：ChatGPT 科研分析与图件方案审阅

## 1. 本轮问题与范围

研究者希望在执行 HRET-F01–F04 绘图前，确认图件是否应突出已有真实实验中的正向结果，尤其是 WP14 D4-PV，并筛选较独立的 Top-K 历史候选，避免大量重叠轨迹挤占展示空间。

本轮只复核已归档开发域证据、图件方案和任务书；未启动 Codex 绘图，未新增模型 Fit、训练、前向推理、检索或 Top-K 重算，未访问 Final Test。WP14/WP15-A 原实验协议、数据身份、模型、指标与历史结果均不修改。

## 2. 关键科研边界

1. 可以用正向、机制响应较清楚的案例作为主图，但必须标注为“代表性机制案例/正向案例”，不能将其写成总体性能结论。
2. 全部目标、日期和负面结果仍须保留在审阅报告或机器可读审计中；不要求所有目标都挤进主图。
3. 候选样本选择应使用可复现的时间独立性规则，不得根据未来 Value 表现事后挑选最漂亮的曲线。
4. WP14 D4 与 WP15-A B1/B2 是不同实验定义，图中必须分别标识；不得把 B2-PV 的结果当成 D4-PV 的内部机制证据。
5. Cold-Val 的 2022-11-28 至 2022-11-30 是一个连续过程，三天不是三个独立寒潮事件，不做显著性推断。
6. 近期 WP15-B/WP17-CPA 模型实验未使用相似检索，不能描述为 RAFT 检索增强预测结果。
7. Final Test 继续 SEALED；完整曲线只能使用已合法归档且通过身份核验的开发域资产。

## 3. 已复核证据

### 3.1 WP14 D4 的定义

D4 是目标专属 Power + 未来 Oracle Weather 的相似性视角，用于检验目标日天气条件匹配能否提高历史 Value 的迁移价值。它是无训练检索诊断，不是新训练的模型内部注意力，也不是已经证明的端到端预测增益。

### 3.2 D4-PV：优先作为正向展示案例

Cold-Val 有效白天、K=20、三天合并（109 points）的归档结果：

| View | RMSE | MAE | Intraday corr | Diff corr | Ramp MAE |
|---|---:|---:|---:|---:|---:|
| D0 | 219.6475 | 191.0743 | 0.8911 | 0.7265 | 23.4821 |
| D4 | 179.4824 | 155.0101 | 0.9307 | 0.7470 | 19.3681 |
| NC1 Random | 339.1672 | 269.2806 | -0.2929 | -0.1785 | 34.1915 |
| NC2 Key-Value mismatch | 388.4456 | 301.1454 | -0.4985 | -0.6176 | 42.0867 |

D4 相对 D0 的描述性改善：RMSE 约 18.3%，MAE 约 18.9%，Ramp MAE 约 17.5%；日内相关和一阶差分相关也提高。此结果足以支持以 D4-PV 为主图，但只能表述为三日连续 Cold-Val 上的 retrieval-only 结果。

### 3.3 D4-PV 候选支持结构

WP14 RETRIEVAL_SUPPORT_DIVERSITY.csv 的 Cold-Val、K=20、D4-PV 结果：

| Query date | Reference dates | Mean footprint overlap | Adjacent pairs | Effective neighbors |
|---|---:|---:|---:|---:|
| 2022-11-28 | 8 | 0.3164 | 14 | 19.9963 |
| 2022-11-29 | 6 | 0.3517 | 16 | 19.9991 |
| 2022-11-30 | 7 | 0.3681 | 14 | 19.9976 |

D4-Wind 的参考日期数分别为 1、2、2，平均 footprint overlap 约 0.9914，且每个 Query 均有 19 个相邻候选对。虽然 D4-Wind 的全时段 RMSE 相对 D0 下降约 55.6%，但其 Cold-Val intraday corr 约 0.048、diff corr 约 -0.055，明显弱于 D0；这说明整体误差改善不能替代动态质量和候选独立性诊断。因此不建议把 D4-Wind 放入主展示图，可在报告中保留为反例。

### 3.4 WP15-A B1/B2-PV：独立的低温支持证据

| Arm | Cold candidate weight | Distinct dates | Value shape corr | Phase error (15-min steps) | Cold events |
|---|---:|---:|---:|---:|---:|
| B1-PV | 0.0000 | 3 | 0.9417 | 4.15 | 0 |
| B2-PV | 0.6718 | 7 | 0.9796 | 1.57 | 2.33 |

B2-PV 的低温候选支持、日期多样性和 Value 形状一致性较好。但 B2 同时改变了功率打分与权重几何，不能把结果归因于单一机制。WP15-A 的正式整体选择仍保留 B0：Cold nMSE 均值 B0/B1/B2 为 0.20989/0.21456/0.22357；不能把 B2-PV 支持度改善说成端到端模型稳定胜出。

### 3.5 WP10 Multi：Key 相似度不等于 Value 迁移质量

WP10 Multi、Cold-Val、period=1 的 PV weighted Value future correlation 分别为 0.9390、0.9294、0.9487；候选 Value dispersion 分别为 0.4318、0.2656、0.3185。相同 Query 的共享 Key Pearson 对 Wind/PV/Load 相同，但各目标 Value 迁移质量不同；例如 2022-11-30 Wind weighted Value future correlation 为 -0.6410，而 PV 为 0.9487。该证据适合用 PV 高亮、Wind/Load 作为灰色目标差异参照，解释 Key–Value 迁移断层。

### 3.6 WP14 PV 的逐日差异不能被聚合值掩盖

WP14 RETRIEVAL_VALUE_METRICS.csv 中 PV daylight 的 D0/D4 逐日 RMSE：
- 11-28：318.98 / 197.38；
- 11-29：145.61 / 179.87；
- 11-30：142.47 / 158.56。

D4 的三日聚合 RMSE 较低，但逐日 RMSE 仅 11-28 明显改善，11-29 和 11-30 反而较高；同时 D4 的每日 diff_corr 略高于 D0，Ramp MAE 在后两日更低。故 HRET-F04 应保留逐日动态与误差信息，不应只展示三日聚合正向数值。

## 4. Top-K 独立候选规则复核

WP10 RETRIEVAL_CASES.csv 的 Uni-PV / Cold-Val / 2022-11-28 / period=1 / rank 1–20 共 20 条。原工作包仅按 Key 区间做贪心去重。

本轮额外复核了更严格的完整候选足迹：以 [key_start, value_end) 作为每个候选的完整时间占用区间，按原始 rank 升序贪心选择与已选区间完全不重叠的候选。结果仍保留 5 个候选，rank 为 1、4、5、9、18。该规则同时避免候选的 Key 与 Value 时间足迹交叉，较单独检查 Key 区间更符合“独立历史轨迹展示”的目标。

完整候选时间足迹不等于独立天气事件；五个候选仍是五个历史时间窗，不得称为五个独立寒潮事件。

## 5. 建议的 HRET-F01–F04 修订方向

### HRET-F01：Query 与独立 Top-K 历史候选
- 保留 WP10 Uni-PV / 2022-11-28 / period=1。
- Top-20 全部保留为淡色背景；重点突出按完整 [Key start, Value end) 足迹去重的五个候选。
- 预期 rank 仍为 1、4、5、9、18。
- 若本机已有 WP10 原始 NPZ 且身份/哈希核验通过，可在同一图中增加真实 Query 与五个候选 Key/Value 轨迹；若资产缺失，只绘制时间足迹，不用元数据伪造功率曲线，不自动下载 WP14 LFS。

### HRET-F02：D4-PV 有效白天检索价值
- 主图仅突出 PV daylight，比较 D0、D4、NC1、NC2。
- 展示 RMSE、MAE、intraday corr、diff corr、Ramp MAE。
- Wind/Load 不强制放入主图；完整数值与解释保留在审阅报告。Load 不存在 D4 结果，严禁补造。
- 标题/图注明确 retrieval-only、Cold-Val 三天单一过程、Oracle-weather 离线条件。

### HRET-F03：PV 候选支持机制
- 主面板使用 WP14 D4-PV 的 reference dates、footprint overlap、adjacent pairs、effective neighbors 和相似分数，覆盖全部三个 Cold-Val 日期。
- 辅助面板单独展示 WP15-A B1/B2-PV 的 cold weight、distinct dates、shape corr、phase error。
- 两组结果分别标明 WP14 D4 与 WP15-A B1/B2，不合并成一条因果链。Wind 只作为报告中的候选集中反例，不强制加入主图。

### HRET-F04：Top-K Value 一致性与逐日迁移
- WP10 Multi 的 PV future correlation / dispersion 作为主展示，Wind/Load 以低饱和度作为跨目标参照。
- 展示 Key score 与 Value future correlation 的关系，突出“共享 Key 排序不保证各目标 Value 同等可迁移”。
- WP14 增加 PV daylight D0/D4 逐日 RMSE 与 diff_corr/Ramp 证据，完整显示三天，不只呈现聚合改善。

## 6. 展示选择与科研完整性

本任务允许“正向案例优先”的可视化组织，但必须遵守：
- 正向案例是机制展示实例，不是总体性能估计。
- 选择理由、指标和数据域必须写入图注/报告。
- 不以单一最优日或单一指标挑选；PV 逐日面板应覆盖三个 Cold-Val 日期。
- 不删除 Wind/Load、D4-Wind 动态短板、Load 无 D4 行、WP15-A B0 仍为正式选择等不利事实；这些内容可以不进入主图，但必须进入审阅报告/完整数据表。
- 所有图均由真实归档数据生成；合成数据只用于测试并标记 SYNTHETIC。
- 不新增训练、推理、检索、Top-K 计算、模型更新或 Test 访问。

## 7. 源证据绑定

| Evidence | Repository path | SHA256 |
|---|---|---|
| WP10 RETRIEVAL_CASES.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/RETRIEVAL_CASES.csv | 5dff3849f4a941f4e6754ba29ec73efea40b5d5aee290b82e68712c44af8c1c9 |
| WP10 RETRIEVAL_VALUE_TRACKING.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP10_20261123/RETRIEVAL_VALUE_TRACKING.csv | ca6eefe104855b1547f687da1790ea813e598b055f3d662551352771a5df5d6a |
| WP14 RETRIEVAL_VIEW_RESULTS.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_VIEW_RESULTS.csv | 37af86936c918727bad8fe157b5504df005b29c0b19b959d58416c35d9e2432a |
| WP14 RETRIEVAL_NEGATIVE_CONTROLS.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_NEGATIVE_CONTROLS.csv | 0e2762e2c53336d254888abefbfed89a45f479d78e1793837ef0e005e3c3ca58 |
| WP14 RETRIEVAL_SUPPORT_DIVERSITY.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_SUPPORT_DIVERSITY.csv | 80ca4b74ee9e35058918beb670fffe32df99cfb8fe62a9ca1f281b961026fee5 |
| WP14 RETRIEVAL_VALUE_METRICS.csv | 10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_VALUE_METRICS.csv | a04084edbab02d8d81eee4abbde3e1b4f393f9c0da1be5e70c19c6e64899d052 |
| WP15-A NEIGHBOR_SUPPORT_SUMMARY.csv | 13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124/NEIGHBOR_SUPPORT_SUMMARY.csv | 2913fcd3a260a04465663336f039f361db1d5a861cbf4466493bf982141984d3 |

## 8. 状态与后续

- HRET-FIGURES V1.0：原始归档版本保持不变，尚未按本轮建议修订。
- 本轮形成 V1.0.1 修订建议，等待研究者确认后再生成新版本协议/任务书/执行提示。
- Codex 绘图执行指令：本轮未发送；本轮未启动任何图件运行。
- WP17-R1 V1.0.1 P0–P3：独立任务，既有授权不变；本轮不等待、不启动、不干扰。
- 新 Fit / training / forward / retrieval recomputation：0。
- Final Test access：0；SEALED。
