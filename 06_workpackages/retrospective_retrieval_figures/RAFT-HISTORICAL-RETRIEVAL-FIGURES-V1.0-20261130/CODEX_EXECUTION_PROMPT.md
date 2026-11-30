# Codex 执行指令：RAFT 历史相似检索证据图件

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-20261130  
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting  
Branch：main  
Input Commit：0c95087be7f7f5c1593bf525af29d7fc44f82f8b  
工作包目录：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0-20261130/

## 一、任务要求

请直接读取本工作包并执行历史检索结果绘图，不要只回复计划，也不要等待 WP17-R1。研究者当前明确需要制作四张历史检索机制图；本任务已经获得“使用已归档历史开发结果绘图”的授权。

开始前：
1. 核对实际 GitHub main HEAD。若 main 已前进，先安全 fast-forward/合并，不得 reset、clean、force push 或覆盖其他窗口新增内容。
2. 读取 AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md、00_governance/CURRENT_RUN_STATUS.md、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、SCIENTIFIC_FIGURE_POLICY_V1.0.md。
3. 检查本地工作区 Git 状态及是否存在正在执行的 WP17-R1 任务。不得终止、覆盖或干扰其他任务；本任务只绘图。
4. 逐个核验 DATA_SOURCE_BINDINGS.csv 中的源路径和 SHA256。GitHub connector 对部分 CSV 的文本读取可能为空；应以本地正式仓库检出文件为准，不能把 connector 空内容误判为文件不存在。

## 二、严格授权范围

允许：
- 读取 DATA_SOURCE_BINDINGS.csv 指定的历史 CSV/JSON；
- 对既有表格做筛选、聚合复算、确定性统计；
- 编写独立绘图脚本、合成验收、绘制 HRET-F01 至 HRET-F04；
- 对原始 Query/Top-K 曲线资产做本机可用性与身份核验，并提交审计报告。

禁止：
- 新 Fit、训练、backward、optimizer update、参数更新；
- 新模型 forward、新检索计算、新 Top-K 搜索；
- 修改冻结的数据划分、候选池、模型、Checkpoint、历史实验协议；
- 访问 Final Test 的任何数据或载荷；
- 自动下载约 222.6 MB 的 WP14 LFS 对象；
- 把历史检索-only Value 结果表述成端到端预测模型已获稳定收益。

本任务实际模型计算数必须为 0；Fit=0；inference=0；retrieval recomputation=0；Final Test access=0。Final Test 继续 SEALED。

WP17-R1 V1.0.1 已有的 P0–P3 诊断授权保持独立，不属于本任务，不得顺带启动或等待其完成。

## 三、必须完成的四张真实图

详细筛选、字段、预期数值和图注请严格使用同目录 FIGURE_SPEC_V1.0.md。

- HRET-F01：WP10 Uni-PV 2022-11-28 period=1 Top-20 候选时间足迹，按 Key 区间贪心选择 5 个非重叠候选；预期原始 rank 为 1、4、5、9、18。必须保留全部 Top-20 辅助面板。
- HRET-F02：WP14 Cold-Val K=20 的 D4、D0、NC1 Random、NC2 Key-Value mismatch 对照；Wind/PV 四组，Load 三组；不得补造 D4-Load。
- HRET-F03：WP15-A Cold-Val B1/B2 × Wind/PV/Load 支持度热力图，展示冷候选权重、不同历史日期数、Value shape_corr、phase error。
- HRET-F04：WP10 Multi period=1 三目标 Value future correlation/dispersion/Key-score relation，加 WP14 K=20 逐日 Value 一阶差分相关。

不要把 Figure 1 画成实际 Query/Top-K 功率曲线；RETRIEVAL_CASES.csv 只有身份与时间窗。原始曲线必须等 P4 资产核验通过后另行决定。

## 四、绘图代码与验收

1. 新建独立脚本：
   07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/plot_historical_retrieval_figures.py

2. 新建测试/合成验收：
   09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130/
   覆盖源字段存在性、筛选后行数、Top-20 非重叠算法、缺失分组、日期顺序、目标顺序、PNG/SVG 输出与非空文件。合成数据仅用于测试，不得输出到正式图件目录。

3. 执行真实绘图，只读历史 CSV，不加载模型，不加载 Checkpoint，不加载原始训练数据，不执行预测或检索。

4. 图件输出：
   12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/
   每张输出 PNG 300 dpi + SVG。

5. 运行回执：
   10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/
   必须包含 FIGURE_RUN_RECEIPT.json、FIGURE_MANIFEST.csv、SYNTHETIC_ACCEPTANCE.json、RAW_TRAJECTORY_ASSET_AUDIT.md。

6. 科研审阅报告：
   13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130/HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md
   明确每张图能支持的结论、不能支持的结论、数据筛选和指标口径。

7. 更新 12_figures/README.md、HANDOFF.md、RESEARCH_STATUS.md、00_governance/CURRENT_RUN_STATUS.md、RESEARCH_RESUME_PROMPT.md 和逐轮科研日志。

## 五、P4：完整 Query/Top-K 曲线资产审计（只核验，不重算）

用户将完整 Query—Top-K 历史功率曲线及未来 Value 曲线列为下一步数据资产核验任务。本任务只做以下检查：
- 检查 WP10 历史工作包是否存在合法 Query/Key/Value NPZ 或其他逐点资产；
- 检查 WP14 RETRIEVAL_TOPK_CASES.csv 对应 LFS 对象是否已在本机缓存，核验对象大小与 SHA256；
- 若本机已有 NPZ，列出文件路径、SHA256、NPZ keys、数组形状、日期覆盖、候选身份映射；
- 明确哪些数组能够重建 Query 历史曲线、Top-K Key 曲线、Top-K 未来 Value 曲线；
- 只检查已归档开发域资产，不读取 Final Test，不进行新的模型 forward 或检索；
- 若资产缺失，登记缺失，不自动拉取 222.6 MB LFS 文件，不造曲线，不生成假数据。

审计结果写入 RAW_TRAJECTORY_ASSET_AUDIT.md。完整曲线是否绘制留待后续科研审阅决定。

## 六、远端归档与完成回执

完成后将脚本、测试、四张真实图、图件索引、执行回执、资产审计、科研报告及更新日志全部提交私人仓库 main。不要只给本机 ZIP。

必须核验：
- 源文件 SHA256 与 DATA_SOURCE_BINDINGS.csv 一致；
- 四张图确由指定历史结果生成；
- 四张图 PNG/SVG 可解码且文件非空；
- HRET-F01 非重叠候选数为 5，rank 预期为 1/4/5/9/18；
- HRET-F02 NC1/NC2 标签正确、Load 的 D4 显示 N/A；
- HRET-F03 B1/B2 结果数值与源表一致；
- HRET-F04 9 个 WP10 目标-日期记录与 WP14 9 个每日 Value 指标记录均正确；
- 无训练、推理、检索重算、参数更新或 Test 访问；
- 远端 main Commit、所有新增路径及 SHA256 真实可回读。

Codex 回执必须报告：Task ID、输入/输出 Commit、branch、所有输出路径、四图状态、源数据 SHA 验证、测试结果、P4 资产审计结果、实际模型计算数、Final Test 状态、未完成项及原因。不得把 FIGURES_PENDING 写成 FIGURES_COMPLETE。
