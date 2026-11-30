# HRET-F01–F04 图件选择与执行任务书修订建议

- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURE-SELECTION-REVIEW-20261130
- 输入 main HEAD：5cc4c07c65b7f4e656fd1b278af12987014a574a
- 状态：PROPOSED / NOT_FROZEN / WAITING_FOR_RESEARCHER_CONFIRMATION
- 适用工作包：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/
- 本建议不替换 V1.0，不构成 Codex 执行指令。

## 1. 建议结论

建议修订图件工作包与 Codex 绘图执行提示，建立版本化 V1.0.1；不修改全局科研绘图政策，不修改 WP10/WP14/WP15-A 的历史实验协议、指标、模型、数据划分或源结果。

核心原则：全量证据审计、优选正向案例展示、负面事实完整记录。

## 2. 四图建议

1. HRET-F01：WP10 Uni-PV 2022-11-28 period=1 Top-20 时间足迹。按原始 rank 升序，以完整候选区间 [key_start, value_end) 做贪心非重叠选择；预期仍为 ranks 1/4/5/9/18。Top-20 作为淡色背景。若本机原始 NPZ 已存在且核验通过，可追加真实 Query/Key/Value 曲线；否则只画时间足迹，不伪造轨迹，不自动下载 LFS。
2. HRET-F02：WP14 D4-PV Cold-Val daylight 的 D0/D4/NC1/NC2 对照，主展示 RMSE、MAE、intraday corr、diff corr、Ramp MAE。Wind/Load 不强制进入主图，完整数据进报告；Load D4 缺失必须标 N/A。
3. HRET-F03：PV 候选支持机制。主面板 WP14 D4-PV 三日参考日期数/窗口重叠/相邻候选/有效邻居/相似分数；辅助面板单独显示 WP15-A B1/B2-PV 冷候选权重、日期数、Value shape corr、phase error。严禁将 D4 与 B2 合并成同一机制或因果链。
4. HRET-F04：WP10 Multi Value future correlation / dispersion / Key-score relation，PV 高亮、Wind/Load 低饱和度参照；WP14 补充 PV daylight D0/D4 逐日 RMSE 与动态相关/Ramp 指标，覆盖三个 Cold-Val 日期。

## 3. 选择纪律

- 可以选择有明确正向机制响应的 PV 作为主展示案例。
- 选择必须由多个相互支持的指标与候选结构共同支撑，不以单一最佳数值或单日挑选。
- 代表性案例不能冒充整体性能，Cold-Val 三天仍是一个连续过程。
- 所有目标、日期、失败/负面结果保留在报告和机器可读审计；不要求都放进主图。
- D4 是 Power + future Oracle Weather；B1/B2 是 WP15-A 独立臂，不可混淆。
- 不新增模型 Fit、forward、retrieval、Top-K 重算或 Final Test 访问。

## 4. V1.0.1 必须同步修改的文件

- START_HERE.md
- FIGURE_SPEC_V1.0.md 的新版本文件（不得覆盖历史 V1.0）
- DATA_SOURCE_BINDINGS.csv（加入 WP14 RETRIEVAL_SUPPORT_DIVERSITY.csv 的精确 SHA256；其余保持源身份）
- CODEX_EXECUTION_PROMPT.md 的新版本文件
- 新增完整执行合同：代表性案例标注、PV daylight 口径、全日期展示、P4 本机资产审计、无 LFS 自动下载、负面事实入报告
- 新增合成验收覆盖：完整 [Key start, Value end) 不重叠算法；缺少 raw NPZ 时只输出时间足迹；存在 raw NPZ 时检查 Query/Top-K 曲线身份和数组形状
- 保留原 V1.0 工作包与文件，标记为历史版本，不静默覆盖。

## 5. 当前授权与状态

研究者已授权使用已归档开发域历史结果进行 HRET 图件绘制；但本轮尚未签发修订版执行提示，也未向 Codex 发出绘图指令。用户确认修订方案后，ChatGPT 再归档 V1.0.1 完整工作包和 Codex 指令；Codex 读取新的 Input Commit 后执行。Final Test 保持 SEALED。
