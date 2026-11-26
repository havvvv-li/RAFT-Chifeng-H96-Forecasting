# Codex工程任务书：WP15-B Cold-Val只读定量诊断

- Task ID：`WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127`
- Repository：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Branch：`main`
- Input Commit：`8ff38c1ed067f64c0b5265eeb7abf37840ed0076`
- Authorization：`AUTHORIZED_LOCAL_READ_ONLY / SANITIZED_DERIVATIVES_ALLOWED`
- New Fit / inference / prediction：`NOT AUTHORIZED`
- Final Test：`SEALED`

## A. 必读

读取AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL、SCIENTIFIC_FIGURE_POLICY、RESEARCH_COLLABORATION_PROTOCOL、REPOSITORY_DIRECTORY_POLICY、当前授权决策、本目录全部文件、WP15-B数据访问政策、RESTRICTED_ASSET_ACCESS_REGISTER、V1.2正式结果、V3.1/V1.2/双Seed冻结协议、FIGURE_MANIFEST/SHA审计和11-27视觉审阅报告。先同步最新main；若HEAD前进，合并新事实，不覆盖或强推。

## B. 源资产及最小读取权限

本机NPZ根目录：
`D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/manual_runs_v12_v31_seed42_3407/`

每个Fit为`<FIT_ID>/DEVELOPMENT_PREDICTIONS.npz`。10项文件大小与SHA见`INPUT_ASSET_MANIFEST.csv`，必须逐项核验。

**仅允许读取5个成员：**
- `C/Cold-Val/dates`
- `C/Cold-Val/day`
- `C/Cold-Val/night`
- `C/Cold-Val/truth`
- `C/Cold-Val/raw`

预期shape分别为(5)、(5,96)、(5,96)、(5,96,3)、(5,96,3)，通道顺序Wind/PV/Load；日期必须为2022-12-13至17。

先只读ZIP成员名和NPY header，再通过精确键访问上列5个成员。禁止批量读取`np.load`中的全部键；禁止读取train_sd、normalized_raw、nonnegative、night_projected、V/Val、C/Val、Val-Aux或其他成员。不得导入Torch或模型代码。**不得复用`07_src/wp15b_v12_figures/render.py`中的`load_fit()`，因为它会批量加载多个槽位和开发域，不符合本轮最小权限。**

若成员结构无法隔离Cold-Val，或文件身份、日期、shape、dtype不符，立即停止并报告，不得读取全域载荷替代。

## C. 实现与执行顺序

1. 核对本机10个NPZ的路径、bytes、SHA256，记录源文件前后SHA。
2. 检查ZIP成员名/NPY header；非授权成员只允许检查名称，不解压其payload。
3. 编写独立脚本：
   - `07_src/wp15b_coldval_quant_diagnostic/analyze.py`
   - `07_src/wp15b_coldval_quant_diagnostic/plot.py`
   - `09_tests/wp15b_coldval_quant_diagnostic/test_synthetic.py`
4. 合成测试覆盖shape/date校验、误差分解恒等式、R²边界、Ramp不跨午夜、PV掩码、Lead分箱、P90/P95事件Precision/Recall、同Seed E0配对、共享文件脱敏、绘图输出。合成图必须标SYNTHETIC。
5. 合成测试全部通过后才读取并计算真实Cold-Val数组。真实点值只在内存处理，不落盘，不打印，不写日志。
6. 只用C/Cold-Val raw预测与truth；同Seed E1–E4分别配对E0。跨Seed不配对。
7. 生成本机LOCAL_ONLY真实曲线PDF；生成共享聚合指标表和聚合图。两类输出物理隔离。
8. 对共享输出逐文件执行人工和脚本脱敏审计。
9. 更新Codex日志、AUDIT_RECEIPT、FIGURE_MANIFEST、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、CHANGELOG。
10. 提交前重核main HEAD，非强推提交；提交后远端逐文件回读并核SHA。

## D. 指标规范

### D1. 整体误差与水平/形状分解
每个Fit×Seed×Target×Day计算Bias=mean(pred-truth)、MAE、RMSE、R²、Pearson。真实方差为零或任一变量无方差时相关/R²记NA。另算五日pooled与五日macro-daily均值，分开呈现。nMAE/nRMSE以Cold-Val本目标真实值标准差归一，标记Cold-Val-scale，不读Train统计量。

CenteredRMSE = sqrt(mean((error-Bias)^2))，并测试恒等式：
`RMSE^2 = Bias^2 + CenteredRMSE^2`。

### D2. 振幅和峰谷相位
逐日计算预测/真实标准差比、Q90-Q10跨度比、range比。峰值/谷值时移=预测极值索引减真实极值索引，单位15min槽和分钟；PV只在day mask中计算，Wind/Load全天。并列极值采用first-index规则，分母接近0记NA。

### D3. Lead区间
H96固定分成8个12点区间：L01–12、L13–24、L25–36、L37–48、L49–60、L61–72、L73–84、L85–96。每区间跨五日聚合MAE/RMSE/Bias/Pearson/nRMSE，不输出96点残差向量。

### D4. Ramp
只在每个目标日内部计算95个相邻差分，禁止跨午夜。Wind/Load全天；PV另报all、day-day、night-night、night/day边界相邻点对。计算Ramp MAE/RMSE/Pearson、符号一致率和平均绝对Ramp比。

### D5. 高Ramp尾部
按每个目标Cold-Val五日真实日内Ramp绝对值计算共同P90/P95阈值，所有Fit/Seed共用。计算真实事件数、预测超阈值数、Precision、Recall、真实极端事件方向一致率。明确这是Cold-Val相对阈值的探索性诊断，不是Train经验阈值，不用于选模。

### D6. PV分段
点掩码：all/day/night/transition（既非day也非night）；Ramp掩码：all/day-day/night-night/night-day boundary。只使用同一Cold-Val的day/night mask。

### D7. 同Seed配对
E1–E4分别对同Seed E0计算候选−E0差值和误差指标相对变化。两Seed分开；均值仅描述，不做显著性推断。不得改变E0正式选择。

## E. 输出合同

本机输出根：
`D:/codex code/RAFT_WP15B_COLDVAL_QUANT_DIAGNOSTIC_LOCAL_20261127/`

本机受限真实曲线目录：
`LOCAL_ONLY_CURVES/`。生成10个Fit身份的真实值—预测值曲线PDF，覆盖五日、三目标；候选臂可叠加同Seed E0。该目录必须在Git工作区之外，绝不上传或发送ChatGPT。

共享结果目录：
`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-27_COLDVAL_QUANT_DIAGNOSTIC/`

至少生成：
- SUMMARY_BY_FIT_TARGET.csv
- DAILY_METRICS.csv
- LEAD_BAND_METRICS.csv
- RAMP_METRICS.csv
- RAMP_TAIL_METRICS.csv
- AMPLITUDE_PHASE_METRICS.csv
- PAIRED_DELTA_VS_E0.csv
- INPUT_ASSET_VERIFICATION.csv
- SANITIZED_DIAGNOSTIC_REPORT.md
- SANITIZED_AUDIT_RECEIPT.json

共享图件目录：
`12_figures/wp15b_v12/COLDVAL_QUANT_DIAGNOSTIC_20261127/`

必须有5张300dpi聚合指标图：
1. lead_band_error_heatmap.png
2. error_decomposition.png
3. amplitude_phase_diagnostics.png
4. ramp_tail_capture.png
5. daily_error_summary.png

另有FIGURE_MANIFEST.csv，逐图绑定source fit/seed、输入Commit、脚本、配置、指标定义和SHA。共享图不得绘制真实逐点曲线、真实/预测散点或逐Lead误差序列。

## F. 数据外传与禁止事项

原始NPZ、任何逐点真值/预测/残差/差分、逐点CSV/JSON、真实曲线图、PDF/PNG/SVG/截图、Checkpoint、原始天气/功率和Test数据均不得上传或发送ChatGPT。只上传合同允许的聚合标量、聚合图、代码、报告、审计元数据。

不训练、不拟合、不推理、不预测；不读取非Cold-Val成员/Train/Context/Val-Aux/Test；不修改V3.1/V1.2/Seed/模型/损失/掩码/正式选择；不构造Persistence；不把连续五天当作五个独立寒潮事件。

## G. 停止条件

源文件缺失、路径不唯一、SHA不符；Cold-Val成员无法隔离；日期/shape/dtype不符；同Seed E0真值/掩码不一致；合成测试失败；脱敏无法证明；main并发冲突无法安全合并，均立即停止并报告，不猜测修复、不扩大读取范围。

## H. Codex完成回执

报告Task ID、输入/输出Commit、10/10源资产核验、实际读取成员白名单、合成测试、目标×Seed覆盖、输出文件及SHA、本机曲线数量与保留声明、共享输出脱敏审计、源NPZ前后SHA、Fit/推理/预测/Test访问计数及未完成事项。
