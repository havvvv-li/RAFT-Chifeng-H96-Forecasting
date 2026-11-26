# Codex工程任务书：WP15-B Cold-Val定量诊断与完整资产归档 V1.1

- Task ID：`WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127`
- Repository：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Branch：`main`
- Workpackage base Commit：`6f2052d18efc288f480e6e9c278c9005327b91e8`
- V1.1 release Commit：`0f98c5ff63129dbe7af669218a81de1e732e7a1f`
- Execution baseline：必须同步并记录执行时最新main HEAD
- Effective decision：`WP15B-FULL-ARTIFACT-ARCHIVE-20261127`
- Standing policy：`00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`
- Authorization：`FULL_DEVELOPMENT_ASSET_ARCHIVE_AUTHORIZED`
- New Fit / inference / prediction：`NOT AUTHORIZED`
- Final Test：`SEALED`

## A. 必读与冲突处理

同步最新main，读取AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG、长期归档政策、最新完整资产授权决策、旧V1.0与本V1.1工作包、V3.1/V1.2/双Seed冻结协议、结果报告、访问登记、源资产映射、科研图件政策及最新视觉审阅。

**本V1.1明确取代V1.0工作包中“NPZ/逐点数组/真实曲线仅本机保存”的旧条款。** V1.0作为历史记录保留，不再作为当前上传许可依据。遇到冲突以2026-11-27完整资产授权决策和长期归档政策为准。

## B. 仓库与资产范围

上传前通过GitHub API核验仓库`visibility=private`。若不是Private，停止上传并报告。

本轮研究者明确授权访问登记中的276项WP15-B开发资产：
- 50项`formal_run`：10个完整`DEVELOPMENT_PREDICTIONS.npz`、30个`V.pt/C.pt/LAST.pt`、10个`COLD_CURVES.svg`；
- 196项`real_figures`真实科研图件；
- 30项`real_figures_authorized_png_derivative`已在仓库授权归档，核验存在和SHA，不重复上传。

以`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv`的最新版本为唯一资产清单。逐项按bytes/SHA256核验。不得凭文件名猜路径；本机来源通过`HISTORICAL_ASSET_INVENTORY.csv`、`LOCAL_TO_REPOSITORY_PATH_MAPPING.csv`及本机原归档根确定。来源路径不唯一或SHA不符即停止该项，不可修改原登记SHA来迁就文件。

建议归档位置：
- formal_run：`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/ARCHIVED_SOURCE_ASSETS/<原relative_path>`
- real_figures：`12_figures/wp15b_v12/REAL_RESULTS_20261126/ARCHIVED_SOURCE_FIGURES/<原relative_path>`
- 已有PNG：保留原目录和原路径。

原件字节不变。目标路径已存在时先比较SHA；相同则记为已归档，不同则新建带版本/日期的路径，禁止静默覆盖。逐项生成来源路径→仓库路径→bytes→SHA256映射。

## C. NPZ完整归档与本轮读取隔离

本机NPZ根：
`D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/manual_runs_v12_v31_seed42_3407/`

每Fit为`<FIT_ID>/DEVELOPMENT_PREDICTIONS.npz`。10个文件身份见`INPUT_ASSET_MANIFEST.csv`。**现在允许将完整NPZ原文件上传到私人GitHub**，包括其全部开发域成员。生成`NPZ_MEMBER_MANIFEST.csv`记录全部成员名、shape、dtype、未压缩/压缩大小（若可得），不必导出所有成员点值。

但本轮定量分析仍严格只读取：
- `C/Cold-Val/dates`
- `C/Cold-Val/day`
- `C/Cold-Val/night`
- `C/Cold-Val/truth`
- `C/Cold-Val/raw`

预期shape：(5)、(5,96)、(5,96)、(5,96,3)、(5,96,3)，目标顺序Wind/PV/Load，日期2022-12-13至17。完整NPZ上传权限不等于当前分析读取其他成员的授权。不得批量加载全部NPZ键；不得读取Train/Context/V/Val/C/Val/Val-Aux或其他成员来替代Cold-Val诊断。Final Test不在授权资产范围，仍不得访问/上传。

## D. ChatGPT可读点值复核包（必须）

GitHub连接器可直接读取文本CSV/JSON/Markdown；NPZ/PT等二进制原件不会自动成为Python环境中的文件。因此除原始NPZ外，必须生成10个可读CSV：
`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-27_COLDVAL_QUANT_DIAGNOSTIC/CHATGPT_REVIEW_DATA/COLDVAL_POINTWISE__<FIT_ID>.csv`

每个CSV使用long format，字段：
`fit_id,arm,seed,date,slot_0_95,time_local,target,truth,raw_prediction,residual,day_mask,night_mask`。
每Fit 5日×96点×3目标共1440行。保留原始数值精度，不四舍五入；不得只给截图或聚合指标。同步提供`NPZ_MEMBER_MANIFEST.csv`、字段字典、单位说明（单位未确认时标为原始功率数值单位）、读取/复算脚本和CSV SHA256。

当前CSV只导出本轮获准的C/Cold-Val raw与truth。其他NPZ成员虽然完整归档，但本轮不展开导出或分析。今后其他开发域实验按长期政策生成对应CSV/JSON复核包。

## E. 定量诊断指标

完整逐项定义见同目录`METRIC_SPEC_V1.0.md`；图件规范见`PLOT_OUTPUT_CONTRACT_V1.0.md`。

严格沿用V1.0指标口径：
1. 每Fit×Seed×Target×Day的Bias、MAE、RMSE、R²、Pearson；五日pooled与macro daily分开；nMAE/nRMSE以Cold-Val真实值标准差归一。
2. Bias/CenteredRMSE分解并验证`RMSE²=Bias²+CenteredRMSE²`。
3. 日内标准差比、Q90-Q10跨度比、range比。
4. 峰谷时移：PV仅day mask，Wind/Load全天。
5. 8个Lead区间，每段12点。
6. 日内Ramp仅95个日内相邻差分，不跨午夜；PV分all/day-day/night-night/night-day boundary。
7. Cold-Val五日真实Ramp绝对值P90/P95探索性尾部捕获；不称为Train阈值。
8. E1–E4分别与同Seed E0配对；两Seed分开，不做显著性推断。
9. 不新增Persistence、不重选E0、不把五日视为五个独立寒潮事件。

## F. 代码、测试和输出

分析代码：
- `07_src/wp15b_coldval_quant_diagnostic/analyze.py`
- `07_src/wp15b_coldval_quant_diagnostic/plot.py`

合成测试：
- `09_tests/wp15b_coldval_quant_diagnostic/test_synthetic.py`
- 测试shape/date、指标恒等式、Ramp边界、PV掩码、Lead分箱、P90/P95、配对、CSV读写和绘图。

共享结果：
`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-27_COLDVAL_QUANT_DIAGNOSTIC/`

至少包括：
- SUMMARY_BY_FIT_TARGET.csv
- DAILY_METRICS.csv
- LEAD_BAND_METRICS.csv
- RAMP_METRICS.csv
- RAMP_TAIL_METRICS.csv
- AMPLITUDE_PHASE_METRICS.csv
- PAIRED_DELTA_VS_E0.csv
- INPUT_ASSET_VERIFICATION.csv
- NPZ_MEMBER_MANIFEST.csv
- SANITIZED_DIAGNOSTIC_REPORT.md
- AUDIT_RECEIPT.json
- CHATGPT_REVIEW_DATA/10个逐点CSV + 字段字典 + SHA清单

图件目录：
`12_figures/wp15b_v12/COLDVAL_QUANT_DIAGNOSTIC_20261127/`
至少有5张聚合指标图：Lead热图、误差分解、振幅/相位、Ramp尾部、逐日误差。真实曲线PDF/PNG/SVG现在允许上传，归档到上述图件目录，并包含FIGURE_MANIFEST与SHA。

## G. 明确禁止与边界

- 不训练、不拟合、不推理、不生成新预测、不载入Checkpoint运行模型。
- 不访问/上传Final Test；不修改V3.1/V1.2/Seed/模型/损失/掩码/正式选择。
- 不上传未取得再分发权的原始天气/功率源数据、秘密、Token、私钥、个人敏感信息。
- 不把完整NPZ归档许可解释为本轮可以计算其他开发域。
- 不删除或覆盖历史资产；不强推；不先上传后删除。

## H. 完成验收与回执

必须报告：
- 输入/输出Commit与仓库Private核验；
- 50项formal_run、196项real_figures、30项PNG的核验/归档状态；
- 每个源资产bytes/SHA及远端路径/SHA；
- 10个NPZ完整上传与NPZ成员目录；
- 10个Cold-Val逐点CSV的行数、字段、SHA；
- 合成测试和真实诊断覆盖；
- 图件数量及SHA；
- 原件源SHA前后不变；
- 新Fit/推理/预测/Test访问均为0；
- 未上传资产及明确原因。
