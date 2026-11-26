# WP15-B V1.2 Cold-Val逐点数组只读定量诊断授权 V1.0

- Decision ID：`WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127`
- 日期：2026-11-27
- 批准者：研究者（本轮ChatGPT对话明确批准）
- 输入 main HEAD：`8ff38c1ed067f64c0b5265eeb7abf37840ed0076`
- 仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
- 状态：`AUTHORIZED_LOCAL_READ_ONLY / SANITIZED_DERIVATIVES_ALLOWED / NOT_YET_EXECUTED`

## 1. 研究者明确批准

研究者批准对WP15-B V1.2现有Cold-Val预测与真值数组进行只读定量诊断，并批准将经脱敏检查的聚合诊断结果、统计表、指标图、科研报告、审计回执和合法分析代码提交至本私人GitHub仓库，供当前ChatGPT读取、审阅和分析。

这是对既有正式结果的后验分析授权，不是新实验拟合或预测授权。

## 2. 本机数据读取范围

仅限10个正式Fit：E0/E1/E2/E3/E4 × Seed42/Seed3407；仅限C槽、Cold-Val、2022-12-13至17。只允许读取NPZ成员：
- `C/Cold-Val/dates`
- `C/Cold-Val/day`
- `C/Cold-Val/night`
- `C/Cold-Val/truth`
- `C/Cold-Val/raw`

10个源文件的路径、字节数和SHA256见工作包 `INPUT_ASSET_MANIFEST.csv`。本机根路径按冻结工程解析：
`D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/manual_runs_v12_v31_seed42_3407/<FIT_ID>/DEVELOPMENT_PREDICTIONS.npz`。

读取前检查ZIP成员名和NPY header；只访问上述Cold-Val成员。若无法隔离Cold-Val成员，立即停止，不得读取其他域/日期作为替代。

## 3. 允许提交GitHub并供ChatGPT审阅

允许提交：
- 合法分析/绘图代码、配置、合成测试；
- 按日/目标/Seed/实验臂聚合的MAE、RMSE、Bias、R²、相关、振幅比、峰谷时移等标量；
- 8个Lead区间的聚合误差；
- 日内Ramp、高Ramp事件计数及Precision/Recall；
- E1–E4相对同Seed E0的配对差值；
- 不含真实逐点曲线的聚合指标图、报告、审计回执、输入身份核验表和图件Manifest。

共享统计不得可逆还原真实逐点观测/预测序列。按日单值统计属于本任务批准的聚合评价输出。

## 4. 明确禁止

原始NPZ、任何逐点真值/预测/残差/差分序列、逐点CSV/JSON、真实曲线图/PDF/PNG/SVG/截图、Checkpoint/权重、原始天气/功率和Test数据不得上传GitHub或发送ChatGPT。

不读取V/Val、C/Val、Val-Aux、Train、Context或Test；不读取train_sd、normalized_raw、nonnegative、night_projected等其他NPZ成员；不加载模型/Checkpoint；不训练、不拟合、不推理、不重新预测；不重算/改变正式选模E0 / NO_ENHANCEMENT；不修改V3.1、V1.2、Seed、模型、损失、标准化或PV掩码。

## 5. 与既有权限制度的关系

`RESTRICTED_ASSET_ACCESS_REGISTER.csv`中10个NPZ的`transfer_permission=none`继续有效。本决定只新增“本机指定Cold-Val成员只读分析”许可，并允许上传第3节的脱敏派生物，不改变NPZ本体的外传权限。

此前`WP15B_V12_CURVE_DIAGNOSTIC_LOCAL_ONLY_V1.0`是本机PDF视觉审阅任务，范围和状态不被本决定自动改变。

Final Test继续`SEALED`。
