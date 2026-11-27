# ChatGPT Review Index · WP15-B V1.2.1

输入Commit e818c268354ec5d71f2736f40a4bb24afc1ed9ac。输出版本以此索引所在Git提交为准；远端验收回执绑定实际资产Commit，后继回执Commit由最终回复提供。

先读[结论与限制](RESULTS_SUMMARY.md)，再读[指标长表](COLDVAL_DIAGNOSTIC_METRICS_LONG.csv)和[逐点表](COLDVAL_POINTWISE_ALL_FITS.csv)。[运行身份](RUN_MANIFEST.csv)和[NPZ成员结构](NPZ_MEMBER_MANIFEST.csv)给出10Fit来源和所有成员shape/dtype/压缩大小。

## 数据字典

逐点表14,400行，字段fit_id/arm/seed/date/slot/time/target/truth/raw_prediction/residual/day_mask/night_mask。slot=0..95，time为北京时间，residual=raw_prediction-truth。单位未经MW认证。CSV保留17位有效数字，pandas读取请用float_precision="round_trip"。

长表字段fit_id/arm/seed/target/scope/date/segment/metric/value/n/scale/comparison。scope为daily、pooled、macro_daily、lead、ramp_daily、ramp_pooled、tail；comparison区分absolute、candidate_minus_E0、relative_percent_vs_E0、distance_to_1_change；n为有效点、对或天数。NA不填零。冻结指标合同为06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.1/METRIC_SPEC_V1.0.md。

## 复算

07_src/wp15b_v12_diagnostics/diagnose.py读取白名单并生成合并表及五图。参数--local-access指向formal_run/real_figures映射，--input-commit记录输入；--output-dir和--figure-dir指定新仓库相对目录，避免覆盖正式输出。测试入口09_tests/wp15b_v12_diagnostics/test_diagnostics.py。环境见ENVIRONMENT.json。已有模型和训练代码位于07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125；协议、注册表SHA见RUN_MANIFEST。

## 图件和资产

五张组合图位于12_figures/wp15b_v12/COLDVAL_QUANT_V1.2.1，其FIGURE_MANIFEST含输入Commit、源表、脚本和SHA。原曲线沿用12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW下10PDF+30PNG。

ARTIFACT_MANIFEST记录276项源路径、size、SHA、用途、归档动作和重建入口；FIGURE_MANIFEST记录198项历史图件，其中2项缺失。assets下10份NPZ原件和30份V/C/LAST权重使用规范身份保留，PT走Git LFS。SHA256_MANIFEST.txt给出核心文件和已有必要源码、配置、协议、日志的路径/大小/真实载荷SHA，AUDIT_RECEIPT记录远端验收。

Cold-Val指标与组合图为REPRODUCIBLE_FROM_REPO；完整训练仍依赖已登记本地开发输入。归档完整NPZ不授权本轮分析其他域。无模型运行、无新预测，Final Test SEALED。
