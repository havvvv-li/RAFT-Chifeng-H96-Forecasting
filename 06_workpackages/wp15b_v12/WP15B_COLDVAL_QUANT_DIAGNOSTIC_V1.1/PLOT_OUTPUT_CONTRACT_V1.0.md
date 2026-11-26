# WP15-B Cold-Val科研绘图输出合同 V1.0

## 1. 输出位置

- 聚合指标表与ChatGPT逐点CSV：`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-27_COLDVAL_QUANT_DIAGNOSTIC/`
- 指标图与真实曲线图：`12_figures/wp15b_v12/COLDVAL_QUANT_DIAGNOSTIC_20261127/`
- 代码：`07_src/wp15b_coldval_quant_diagnostic/`
- 测试：`09_tests/wp15b_coldval_quant_diagnostic/`

## 2. ChatGPT可读逐点CSV

每Fit一份long-format CSV，字段与`CHATGPT_REVIEW_BUNDLE_SPEC.md`一致。每Fit 1440行，保留原始精度；包含真值、raw预测、残差、日期、时刻索引、目标和PV掩码。CSV必须与NPZ SHA、Fit ID、Seed、脚本Commit和导出配置绑定。

## 3. 真实曲线图

10个Fit各一份Cold-Val五日真实值与raw预测对照PDF；Wind/PV/Load分面，日期顺序固定。E1–E4可附同Seed E0对照，但不得混Seed。使用统一目标量纲和可比较坐标轴。真实曲线PDF及PNG可按长期归档政策上传GitHub。图注注明C槽、Cold-Val、日期、15min、raw预测、Fit ID和Seed。

## 4. 聚合指标图

至少5张300dpi PNG：
1. `lead_band_error_heatmap.png`：8个Lead区间MAE/nRMSE热图，按目标分面；
2. `error_decomposition.png`：Bias、CenteredRMSE、RMSE分解；
3. `amplitude_phase_diagnostics.png`：振幅比、峰谷时移；
4. `ramp_tail_capture.png`：Ramp误差和P90/P95事件捕获；
5. `daily_error_summary.png`：逐日误差指标热图/点图。

色盲友好配色，清楚轴名、图例和单位。不得使用3D、装饰性渐变或无依据平滑。所有图件写入FIGURE_MANIFEST.csv，记录输入Commit、脚本/配置、Fit/Seed、指标定义、输出SHA。

## 5. 图件审计

上传前检查文件可解码、尺寸、页数、轴标签、日期、目标、Seed、数据域和SHA。禁止将合成数据图标成真实结果；合成图必须醒目标注SYNTHETIC。
