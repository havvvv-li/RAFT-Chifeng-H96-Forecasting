# HRET V1.2.0 八图精选与轻量验收合同

## 1. 版本原则
- V1.0.1原四图和V1.1.0六图工作包均保持原样。
- F01–F06完整继承V1.1.0图义、筛选、源绑定、指标口径与解释边界；以V1.2.0 FIGURE_SPEC及V1.1.0验收合同为准。
- F07/F08只用WP15-A已归档逐点预测；与WP10/WP14机制图分组。
- 可精选代表性窗口/Seed用于阶段汇报，但不将单例说成跨Seed稳定收益。
- WP10/WP14检索诊断没有Seed维度，不得虚构Seed。

## 2. 八图核心验收
1. F01：Top-20完整；rank-first完整足迹非重叠选择1/4/5/9/18；Key/Value窗口区分正确。
2. F02：D0/D4/NC1/NC2五指标正确；三日D0/D4 RMSE完整，保留反向日期。
3. F03：三日支持数据正确；有效邻居约20仅作注释；热力图归一化规则清楚。
4. F04：WP10 Multi九条记录完整；字段不混淆；两张热力图和散点字段正确。
5. F05：NPZ成员/shape/rank映射正确；候选分布带不能称置信区间；无合法真值映射则不叠加真值。
6. F06：PV/Wind候选足迹仅在本机LFS和映射可用时画；否则汇总点图，不下载LFS、不造窗口。
7. F07：Cold-Val三日、每日96点、truth/B0/B2身份正确；不以两日导出CSV代替三日源；保留原始负值。
8. F08：只有WP15-A现有Ordinary-Val同目标连续5–7天逐点预测可绘制；否则N/A，不新增Forward。
9. 跨Seed时明确非配对代表性案例；Manifest保留Seed/模型臂/Checkpoint映射。
10. 全部中文、图注置底、图型符合规范；PNG 300 dpi与SVG可打开。
11. 最小Manifest记录图号、源文件、目标、域、日期、Seed、实验臂、Checkpoint、精选理由和输出路径。
12. 不修改V1.0.1/V1.1.0或源实验数据。

## 3. 轻量交付
- F01–F08 PNG/SVG（F08无数据则N/A并说明）。
- 一套可复现绘图脚本。
- 一个FIGURE_MANIFEST.csv。
- 一份简短运行回执，记录输入/输出Commit、图件状态、来源映射、配对性质、N/A原因及计算边界。
- 仅做必要源文件存在性/哈希核验和PNG/SVG可打开检查。
- 更新HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS并提交main。

不要求复杂synthetic测试框架、全面资产清理、全仓库大审计或无关报告。V1.1.0的图义和科研解释边界仍有效。

## 4. 计算边界
Fit=0；training=0；model forward/inference=0；new prediction=0；backward=0；optimizer update=0；retrieval recomputation=0；Top-K search/reorder=0；Final Test access=0。Final Test保持SEALED。
