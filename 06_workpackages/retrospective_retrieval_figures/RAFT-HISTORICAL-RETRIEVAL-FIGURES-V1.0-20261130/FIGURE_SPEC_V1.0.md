# 四张历史检索证据图：科学绘图规范 V1.0

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130  
输入基线：main / 0c95087be7f7f5c1593bf525af29d7fc44f82f8b  
适用规范：00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md

## 总体原则

- 仅使用 DATA_SOURCE_BINDINGS.csv 列出的已归档历史结果。
- 本批是历史检索机制诊断图，不是新预测实验结果图。
- Cold-Val 的 2022-11-28 至 2022-11-30 是一个连续过程；不能将三天当成三个独立寒潮样本，也不做显著性检验。
- 检索-only Value 指标不得写成端到端模型预测指标。
- 不得将候选窗口数量等同于独立历史事件数；重叠 Key/Value 窗口必须明确区分。
- 数据源未提供单位时，不自行标注 MW、kW 等单位。可用 RMSE、MAE 原始数值轴，并在图注说明沿用源文件物理口径。
- 输出 PNG 300 dpi 和可编辑 SVG；统一字体、图例、轴线和色盲友好配色。不要使用过度装饰、三维效果或虚假平滑。
- 真实图件必须由真实历史 CSV 绘制；合成测试只验证绘图流程，若输出合成图必须显式标记 SYNTHETIC 且不得放入正式图件目录。

---

## HRET-F01：Uni-PV Query 与非重叠 Top-K 历史候选时间足迹

**科研问题**：原始 Top-20 是否由多个独立历史片段构成，还是大量相邻重叠窗口重复占据候选列表？

**数据源**：WP10 RETRIEVAL_CASES.csv。

**固定筛选**：
- mode = Uni-PV
- domain = Cold-Val
- date = 2022-11-28
- period = 1
- rank = 1..20

**处理规则**：
1. 先按原始 rank 升序排列。
2. 以 Key 的 [key_start, key_end) 为区间，按原始 rank 顺序贪心选择与已选 Key 区间完全不重叠的候选。
3. 主图预期选出 5 个候选，rank = 1、4、5、9、18。若实际源数据与该预期不一致，先停止并报告，不得硬编码覆盖数据。
4. 图中保留原始 rank。可按时间顺序排列展示，但不能改变 rank 身份。
5. 同时显示每个候选的 Key 区间和其对应 Value 区间，明确 Key 与未来 Value 的边界。
6. 辅助面板显示完整 Top-20 的 Key 时间足迹；突出显示五个非重叠代表候选。

**推荐布局**：
- A：Top-20 全部 Key 窗口的时间轴/区间图，rank 1–20 逐行排列。
- B：五个非重叠代表候选的 Key→Value 时间窗，按时间排序，标注原始 rank、Key 起止、Value 起止。
- 图标题注明 Query = 2022-11-28、Uni-PV、period=1、Cold-Val。

**重要限制**：RETRIEVAL_CASES.csv 提供候选身份和时间窗，不提供原始功率曲线。因此本图只能称为“候选时间足迹/时间分布图”，不得画成 Query 与候选的实际功率曲线。

---

## HRET-F02：D4、D0、Random 与 Key-Value mismatch 检索-only 对照

**科研问题**：不同 Key 检索视角是否找到未来 Value 更有迁移价值的历史案例？

**数据源**：
- WP14 Layer A RETRIEVAL_VIEW_RESULTS.csv：D0、D4。
- WP14 Layer A RETRIEVAL_NEGATIVE_CONTROLS.csv：NC1、NC2。
- WP14 预注册文件已明确 NC1=Random retrieval，NC2=Key-Value mismatch。

**固定筛选**：
- domain = Cold-Val
- k = 20
- segment = all
- 使用源文件中 Cold-Val 聚合行（3 days / 288 points）
- target = Wind / PV / Load

**绘图内容**：
- Wind、PV、Load 分别独立分面，避免三个目标原始尺度不同造成视觉误导。
- 主面板用 RMSE 比较 D0、D4、NC1、NC2；另一个面板显示 MAE。
- Wind/PV 显示 D0、D4、NC1、NC2。
- Load 显示 D0、NC1、NC2。归档结果中没有 D4-Load 行，必须标记 N/A / no archived result，不得补零或推测。
- 可标注 D4 相对 D0 的描述性误差下降比例，但不能添加显著性或置信区间。

**已核验的 Cold-Val 聚合参考值**：

| Target | View | MAE | RMSE |
|---|---|---:|---:|
| Wind | D0 | 729.7875 | 926.9165 |
| Wind | D4 | 316.8758 | 411.2291 |
| Wind | NC1 Random | 1344.5936 | 1384.5733 |
| Wind | NC2 mismatch | 1272.1536 | 1403.2793 |
| PV | D0 | 91.9577 | 144.0811 |
| PV | D4 | 59.2131 | 110.4508 |
| PV | NC1 Random | 196.4366 | 243.3318 |
| PV | NC2 mismatch | 229.9575 | 320.4026 |
| Load | D0 | 317.1614 | 363.9569 |
| Load | NC1 Random | 488.6545 | 509.3954 |
| Load | NC2 mismatch | 483.8894 | 517.8332 |

D4 相对 D0 的聚合 RMSE 下降约为 Wind 55.6%、PV 23.3%；MAE 下降约为 Wind 56.6%、PV 35.6%。Load 没有归档 D4 结果。

**图注必须写明**：
- 这是检索-only 加权 Value 的离线评价，不是 WP15-B/WP17-CPA 的端到端预测结果。
- 3 天是一个连续 Cold-Val 过程；聚合值是描述性评价，不支持独立样本显著性推断。
- D4 对 Wind/PV 有正向检索价值，但不能由此推出整个 RAFT 集成模型已经获得稳定预测收益。

---

## HRET-F03：B1/B2 风光荷低温历史候选支持度热力图

**科研问题**：Top-K 候选是否真正覆盖 Train 中的低温过程，候选日期是否多样，候选未来 Value 是否具有目标形状一致性？

**数据源**：WP15-A NEIGHBOR_SUPPORT_SUMMARY.csv。

**固定筛选**：
- domain = Cold-Val
- arm = B1、B2
- target = Wind、PV、Load

**必须展示的四项指标**：
1. cold_train_weight：冷候选权重；
2. distinct_dates：Top-K 候选覆盖的不同历史日期数；
3. shape_corr：候选 Value 形状相关性；
4. phase_error_steps：时间相位偏差（15 min steps）。

采用四个并列热力图，每个指标独立色阶并标注原始数值；不得把不同单位的指标强行共用同一色阶。可在单元格下方附 cold_train_events。

**已核验的 Cold-Val 参考值**：

| Arm | Target | Cold weight | Distinct dates | Shape corr | Phase error steps | Cold events |
|---|---|---:|---:|---:|---:|---:|
| B1 | Load | 0.0000 | 3.00 | 0.6679 | 4.15 | 0.00 |
| B1 | PV | 0.0000 | 3.00 | 0.9417 | 4.15 | 0.00 |
| B1 | Wind | 0.0000 | 3.00 | 0.4045 | 4.15 | 0.00 |
| B2 | Load | 0.0000 | 3.00 | 0.6679 | 4.15 | 0.00 |
| B2 | PV | 0.6718 | 7.00 | 0.9796 | 1.57 | 2.33 |
| B2 | Wind | 0.2844 | 1.67 | 0.0482 | 16.12 | 0.33 |

**解释边界**：
- B1 三个目标的冷候选权重均为 0。
- B2-PV 的冷候选支持、日期多样性、形状相关性明显改善。
- B2-Wind 虽有一定冷候选权重，但日期覆盖很少、相位误差很大、Value 形状相关性很低。
- B2-Load 与 B1 相同，不能称为改善。
- WP15-A 报告明确指出 B2 相对 B1 同时改变功率打分与权重几何；不得将差异归因于某一个单独因素。
- 本图是历史候选支持度诊断，不是预测误差改善图。

---

## HRET-F04：Top-K Value 未来一致性、候选分歧与 Key–Value 迁移关系

**科研问题**：Key 相似是否能可靠预测未来 Value 的迁移价值？不同目标的候选 Value 是否一致？

**数据源**：
- WP10 RETRIEVAL_VALUE_TRACKING.csv；
- WP14 Layer A RETRIEVAL_VALUE_METRICS.csv。

**Panel A/B/C：WP10 Multi，共享 Key 排序下的跨目标比较**
固定筛选：
- mode = Multi
- domain = Cold-Val
- period = 1
- date = 2022-11-28、2022-11-29、2022-11-30
- channel = Wind、PV、Load

A：weighted_value_future_corr 热力图（日期 × 目标）。  
B：neighbor_value_dispersion_norm 热力图（日期 × 目标）。  
C：key_score_vs_future_corr 与 weighted_value_future_corr 的散点关系；标注日期和目标。可在副标注中展示 pearson_mean，帮助读者识别共享 Key 相似水平。

**WP10 已核验的关键参考值**：

| Date | Target | Mean Key Pearson | Key score–future corr | Value dispersion | Weighted Value future corr |
|---|---|---:|---:|---:|---:|
| 11-28 | Wind | 0.6262 | 0.4636 | 0.6139 | 0.9663 |
| 11-28 | PV | 0.6262 | 0.5522 | 0.4318 | 0.9390 |
| 11-28 | Load | 0.6262 | 0.0843 | 0.5749 | 0.9399 |
| 11-29 | Wind | 0.7156 | -0.0010 | 0.4090 | 0.8855 |
| 11-29 | PV | 0.7156 | 0.6825 | 0.2656 | 0.9294 |
| 11-29 | Load | 0.7156 | 0.3757 | 0.4871 | 0.7512 |
| 11-30 | Wind | 0.6851 | -0.1949 | 0.3043 | -0.6410 |
| 11-30 | PV | 0.6851 | 0.4952 | 0.3185 | 0.9487 |
| 11-30 | Load | 0.6851 | -0.1600 | 0.4238 | 0.3021 |

这组结果表明：共享 Key 的平均 Pearson 在同一 Query 下对三个目标相同，但 Value 迁移结果明显不同。尤其 11-30，Key 相似度仍较高，而 Wind 的 weighted Value future correlation 已转为负值；PV 仍保持较高相关，Load 处于较低水平。不能将 Key Pearson 直接解释为未来 Value 可迁移性。

**Panel D：WP14 K=20 的逐日 Value 形状诊断**
固定筛选：
- domain = Cold-Val
- segment = all
- k = 20
- Wind/PV 使用 D4；Load 使用 D0（历史归档的目标视角）
- 指标使用 diff_corr（一阶差分相关），日期为 11-28、11-29、11-30。

| Date | Wind D4 diff_corr | PV D4 diff_corr | Load D0 diff_corr |
|---|---:|---:|---:|
| 11-28 | -0.2661 | 0.3716 | 0.2537 |
| 11-29 | -0.0141 | 0.9289 | 0.0789 |
| 11-30 | 0.1150 | 0.9371 | 0.2441 |

Panel D 使用热力图或点图，显示每日 Value 动态形状一致性；可以在附表给出 RMSE，但不要将不同目标的原始尺度混合。

**严格限制**：
- WP14 RETRIEVAL_VALUE_METRICS.csv 中 D0/D4/NC1/NC2 的 Cold-Val 检索视角指标为 K=20；不得从该文件虚构 K=1/5/10 的 Value 指标或 K 敏感性曲线。
- neighbor_value_dispersion_norm 是候选 Value 分歧描述量，不是校准预测区间或不确定性置信区间。
- future correlation 是历史离线评价指标；真实未来功率不得参与 Query 排序、候选选择或检索权重。
- 本图展示的是历史检索 Value 的评价证据，不代表端到端模型预测结果。

---

## 图件输出与验收合同

每张图输出：
- PNG，300 dpi；
- SVG，可编辑矢量图；
- 图件说明/数据筛选/图注写入报告。

每批必须包含：
1. 独立绘图脚本，可从归档 CSV 重绘，不依赖训练或模型加载；
2. 合成验收测试，验证日期筛选、缺失值、空分组、目标顺序、图例和输出；
3. 四张真实图件；
4. FIGURE_MANIFEST.csv，至少包含 figure_id、protocol、split、stage、batch_id、domain、date_range、target、figure_type、source_result_paths、source_commit、script_path、output_paths、status、notes；
5. FIGURE_RUN_RECEIPT.json，记录运行时间、Python/Matplotlib 版本、源文件 SHA256、图件路径、图件 SHA256、图件尺寸和 DPI；
6. HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md，解释四图能支持什么结论、不能支持什么结论；
7. RAW_TRAJECTORY_ASSET_AUDIT.md，记录 WP10 NPZ 与 WP14 LFS 原始轨迹资产是否在本机存在、SHA256、NPZ keys/shapes 和是否足以重建 Query/Top-K Key/Value 曲线。

图件 ID 与建议文件名：
- HRET-F01_WP10_UniPV_20221128_Top20_Footprint.png/.svg
- HRET-F02_WP14_ColdVal_D4_D0_NC1_NC2.png/.svg
- HRET-F03_WP15A_ColdSupport_B1_B2.png/.svg
- HRET-F04_WP10_WP14_ValueConsistency.png/.svg

原始 Query/Top-K 曲线资产只做本机可用性核验；本任务不自动下载约 222.6 MB 的 WP14 LFS 对象，不重新执行检索，不生成虚构轨迹。若资产已在本机且身份核验通过，先在审计报告中登记，后续再单独决定是否绘制完整曲线。
