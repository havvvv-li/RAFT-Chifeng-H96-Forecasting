# HRET V1.0.1 精选规则与输出验收合同

## 1. 展示精选规则

本任务允许 BEST-EVIDENCE SHOWCASE：
- 可以优先选择表现最好的真实 Seed、日期、目标或实验臂作为主图案例；
- 选择对象必须来自已完成并归档的开发域结果，不得为展示而新增训练、推理或检索；
- 图注写明具体 Seed（如适用）、日期、目标、实验臂、数据域和指标；
- 单个最佳案例只能称为精选/展示案例，不得称为总体性能、平均性能或稳定提升；
- 全部已有注册结果和负面结果在审阅报告/机器可读表保留，不要求全部塞入主图。

当前 WP10/WP14 检索诊断没有 Seed 维度，不能编造 Seed。不得混入 WP15-B/WP17-CPA 非检索模型预测结果。

## 2. 固定展示选择

- F01：WP10 Uni-PV 2022-11-28 period=1 Top-20，rank-first 完整时间足迹去重，预期 ranks=1/4/5/9/18。
- F02：D4-PV daylight 三日聚合为主，11-28 作为正向展示日；11-29/30 逐日结果仍显示或在同图紧凑附表保留。
- F03：D4-PV 支持机制三天全保留，11-28 高亮；Wind/Load 不强制进入主图。
- F04：WP10 Multi 三日全部 9 条目标记录，PV 高亮，Wind/Load 低饱和度参照。
- WP15-A B2-PV：仅作为独立辅助证据记入报告，不和 D4 合并。

## 3. 计算边界

允许读取绑定的历史 CSV/JSON、核验身份、确定性筛选排序、非重叠区间选择、指标复算和绘图；检查本机已存在的 NPZ/LFS 缓存。

禁止新 Fit、训练、backward、optimizer update、参数更新、模型 forward、新检索、新 Top-K 搜索/重排、数据划分或 Checkpoint 修改、Final Test 访问、自动下载 LFS。

## 4. 最小验收

1. 绑定源 SHA256 与登记值一致；若源版本不符，停止使用并报告，不自行替换。
2. F01 Top-20 筛选正确；完整 [key_start,value_end) 贪心结果与真实记录一致，预期 ranks 1/4/5/9/18。
3. F02 D0/D4/NC1/NC2 标签与 PV daylight 109-point 聚合口径核对；三天逐日 RMSE 保留；不得标为 H96 forecast。
4. F03 三天 D4-PV 支持数据与源表一致；11-28 高亮，其余两天保留。
5. F04 九条 WP10 Multi 目标-日期记录全部保留；Key 与 Value 指标字段不混淆。
6. 四张 PNG/SVG 可解码、非空；PNG 300 dpi；轴、单位、图例、图注可读。
7. 原始轨迹不存在时，F01/F02 使用时间足迹/指标回退版，不阻塞其余图，不伪造曲线或下载 LFS。
8. FIGURE_MANIFEST.csv、FIGURE_RUN_RECEIPT.json 记录源 Commit、源 SHA、筛选条件、精选理由、输出路径及 SHA256。
9. 审阅报告保留未进主图的 Wind/Load、D4-Wind 候选集中、D4-Load 缺失、WP15-A B2 与正式 B0 选择差异、三日逐日不一致等事实。
10. Fit/training/forward/retrieval recomputation/Test access 均为 0；Final Test SEALED。

## 5. 交付

独立绘图脚本；最小合成验收脚本与 JSON；四张真实图 PNG 300 dpi + SVG；FIGURE_MANIFEST.csv；FIGURE_RUN_RECEIPT.json；RAW_TRAJECTORY_ASSET_AUDIT.md；HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md；更新图件总索引、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、RESEARCH_RESUME_PROMPT 和 Codex 工程日志。

不要求额外训练、模型诊断、统计显著性检验或与本批四图无关的资产清理。
