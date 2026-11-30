# HRET V1.0.1 汇报精选图件修订与工作包归档

- 日期：2026-11-30
- Task ID：RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130
- 角色：ChatGPT 科研审阅、精选策略、图件协议与 Codex 工作包编制
- Input main HEAD：d91d0e8265f462bf70c96ff77cffb4f5e2aa35d1

## 本轮工作

恢复私人仓库实际最新状态，读取协作规则、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、逐轮归档与科研绘图政策、上一轮 HRET 审阅和 V1.0 工作包。核实上一轮提交只包含审阅、决策建议、日志及状态更新；新版数据绑定、Codex 指令和验收合同尚未提交。

研究者明确四图用于阶段汇报，应优先展示现有实验中表现较好、机制响应清楚的目标/日期/Seed（若有），选择低重叠相似样本。由此将任务定位为 BEST-EVIDENCE SHOWCASE，并建立 V1.0.1。主图精选不替代完整证据审计，所有不利结果仍须留存。

## 关键证据与选择

- D4-PV daylight 三日聚合 RMSE D0/D4=219.6475/179.4824，MAE=191.0743/155.0101，intraday corr=0.8911/0.9307，diff corr=0.7265/0.7470，Ramp MAE=23.4821/19.3681。
- 11-28 是 D4-PV 更强的正向逐日案例，RMSE D0/D4=318.98/197.38；11-29、11-30 的 D4 RMSE 高于 D0，必须在逐日结果中保留。
- D4-PV reference dates=8/6/7，mean footprint overlap=0.3164/0.3517/0.3681，adjacent pairs=14/16/14，有效邻居约20。
- WP10 Multi PV weighted Value future correlation=0.9390/0.9294/0.9487；2022-11-30 Wind=-0.6410，说明共享 Key 相似度不保证不同目标 Value 同等可迁移。
- WP10 Uni-PV 2022-11-28 Top-20 按完整 [key_start,value_end) 时间足迹 rank-first 贪心去重，预期 ranks=1/4/5/9/18。
- WP15-A B2-PV 是独立实验，不作为 D4 机制证据；仅在报告中保留。

## 本轮决策

建立四图 V1.0.1：F01 Query 与低重叠 Top-K 历史样本；F02 D4-PV daylight 检索-only 正向结果；F03 D4-PV 候选支持机制；F04 WP10 Multi Key–Value 迁移差异。

保留 V1.0；不改全局绘图政策与历史实验协议。无新 Fit/训练/forward/检索重算/Test 访问。原始轨迹只检查本机现存资产，缺失则使用时间足迹/指标回退，不自动下载 LFS。

## 文件与下一步

新增 V1.0.1 工作包及精选验收合同、Codex 一次性执行指令；更新 HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS、12_figures/README.md。

Codex 尚未执行；真实图件 FIGURES_PENDING。下一步将新工作包 Commit 和 CODEX_EXECUTION_PROMPT.md 提供给 Codex，在现有绘图授权边界内一次性绘制四图并提交脚本、测试、图件、Manifest、运行回执和审阅报告。WP17-R1 不作为前置条件。Final Test SEALED。
