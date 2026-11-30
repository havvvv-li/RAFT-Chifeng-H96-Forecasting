# Codex 一次性执行指令：HRET 历史检索精选四图 V1.0.1

Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130  
Repository：havvvv-li/RAFT-Chifeng-H96-Forecasting  
Branch：main  
Input Commit：执行时 GitHub main 的实际最新 HEAD（V1.0.1 初始工作包 Commit：ce0dfe7d4be369f2a43b9098171e2856aca7bb74；执行前重新核验，不使用旧 HEAD）。Evidence baseline：d91d0e8265f462bf70c96ff77cffb4f5e2aa35d1  
Work package：06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130/

## 一、执行目标

请在真实本机 Windows 研究工作区读取本工作包，按 FIGURE_SPEC_V1.0.1.md 一次性完成四张精选图、脚本、最小合成验收、真实结果审阅报告和 GitHub 归档。不要只返回计划，不要等待 WP17-R1，也不要重设计已冻结的历史实验。

V1.0 保留为历史版本；本次执行只使用 V1.0.1。

## 二、开始前

1. 同步并核验 main 最新 HEAD。若已前进，安全 fast-forward/合并，不得 reset、clean、force push 或覆盖其他窗口新增内容。
2. 读取 AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md、00_governance/CURRENT_RUN_STATUS.md、逐轮归档协议、科研绘图政策和本工作包全部文件。
3. 检查本机仓库状态及本任务源文件；不得终止、覆盖或干扰其他运行任务。
4. 逐项核验 DATA_SOURCE_BINDINGS.csv 源文件 SHA256。连接器读取为空不代表本地文件不存在，以正式本机仓库文件和 SHA256 为准。

## 三、严格授权

允许：读取绑定的历史开发域 CSV/JSON；确定性筛选、复算、非重叠区间选择和绘图；检查本机已存在的 NPZ/LFS 资产。

禁止：新 Fit、训练、backward、optimizer update、参数更新、新模型 forward、新检索、新 Top-K 搜索/重排、修改历史数据划分/候选池/模型/Checkpoint/实验协议/指标定义、Final Test 访问、自动下载约 222.6 MB 的 WP14 LFS 对象、将 retrieval-only Value 评价写成端到端 H96 预测收益。

Fit=0；training=0；backward=0；optimizer update=0；forward=0；retrieval recomputation=0；Final Test access=0。Final Test SEALED。WP17-R1 独立，不等待、不启动、不干扰。

## 四、四图

- F01：WP10 Uni-PV 2022-11-28 period=1 Top-20 完整 Key–Value 足迹；rank-first 贪心非重叠候选，预期 ranks 1/4/5/9/18。若本机已有且身份核验通过的 Query/Key/Value 原始轨迹，追加真实曲线；否则时间足迹回退版照常完成。
- F02：WP14 D4-PV Cold-Val daylight；D0/D4/NC1/NC2 五指标。11-28 作为正向案例高亮，三天逐日 RMSE 必须保留。若本机已有合法逐点 Value 资产可加曲线，否则指标图照常完成。
- F03：WP14 D4-PV 三日支持多样性；展示 reference dates、footprint overlap、adjacent pairs、effective neighbors。11-28 高亮，三天均保留。D4-Wind 和无 D4-Load 等负面/缺失事实进入报告，不强制塞入主图。
- F04：WP10 Multi 三日 × Wind/PV/Load Key–Value 迁移关系；PV 高亮，Wind/Load 低饱和度参照；九条记录全部保留。

WP15-A B2-PV 只作为独立辅助证据写入报告，不能混入 D4 机制链。不要从 WP15-B/WP17-CPA 取模型预测曲线混作检索结果。

## 五、最小工程交付

1. 绘图脚本：
   07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/plot_hret_figures.py
2. 最小合成验收：
   09_tests/historical_retrieval_figures/RETRO_FIGURES_20261130_V1_0_1/
   检查筛选、完整足迹非重叠选择、缺失/空分组、图例与 PNG/SVG 输出。合成图标 SYNTHETIC，不进入正式图件目录。
3. 四张真实图：
   12_figures/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/
   每张 PNG 300 dpi + SVG。
4. 运行回执：
   10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/
   包含 FIGURE_MANIFEST.csv、FIGURE_RUN_RECEIPT.json、SYNTHETIC_ACCEPTANCE.json、RAW_TRAJECTORY_ASSET_AUDIT.md。
5. 审阅报告：
   13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/HISTORICAL_RETRIEVAL_FIGURE_REVIEW.md
   说明精选理由、四图支持/不支持的结论、完整负面结果、源身份和指标口径。

## 六、原始资产审计

只检查本机已存在的 WP10 NPZ/逐点资产及 WP14 RETRIEVAL_TOPK_CASES.csv LFS 缓存。记录路径、SHA256、NPZ keys、数组形状、日期覆盖、候选身份映射；说明能否重建 Query、Top-K Key 和未来 Value 曲线。若缺失，只登记并采用时间足迹/指标回退方案；不自动下载 LFS，不因曲线资产缺失阻塞其余图件。

## 七、视觉要求

图面简洁、信息密度高、字体清晰、标题和图例不拥挤。PV 是主要强调对象；Wind/Load 仅作为有解释价值的低饱和度参照。不要为目标齐全强制加入表现差或无结果的分面。精选理由和案例身份写入图注/Manifest。

## 八、归档验收

将脚本、测试、四张真实图、Manifest、运行回执、资产审计、审阅报告和工程日志提交私人仓库 main。写前重新核对 HEAD，不强推；提交后逐文件回读并核验 SHA256。

最低核验：四张 PNG/SVG 可解码且非空，PNG 300 dpi；F01 完整足迹选择实际结果正确；F02 标签与 PV daylight 口径正确且保留三日逐日 RMSE；F03 三日 D4-PV 支持指标与源表一致；F04 九条 WP10 Multi 记录完整；源 SHA256 一致；无训练、推理、检索重算或 Test 访问；Final Test SEALED。

Codex 回执必须包含 Task ID、输入/输出 Commit、branch、四图状态、源 SHA 验证、测试结果、输出路径、原始资产审计、模型计算数、Final Test 状态和未完成事项。不得把 FIGURES_PENDING 写成 FIGURES_COMPLETE。

不要求额外训练、模型诊断、显著性检验或与四图无关的资产清理。
