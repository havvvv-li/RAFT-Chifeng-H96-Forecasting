# WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127-V1.2.1

## 2026-11-27 · WP15B Cold-Val定量诊断V1.2.1

输入e818c268354ec5d71f2736f40a4bb24afc1ed9ac。276项源哈希通过；10份原始NPZ、30份必要权重归档。14,400行逐点表、21,360行指标长表与五张组合图完成。E0 / NO_ENHANCEMENT继续有效。报告与审阅索引位于 10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1。Wind/Load pooled与逐日指标及Ramp差异已量化。未新增Fit、推理或预测，Final Test SEALED。远端验收见本批AUDIT_RECEIPT。

源位置由LOCAL_ACCESS.json定位，冻结运行及历史图件未写回。分析代码07_src/wp15b_v12_diagnostics/diagnose.py；验收代码09_tests/wp15b_v12_diagnostics/test_diagnostics.py。合成验收先于真实分析，另从CSV独立复算RMSE和同Seed配对。PRDFA V2.1固定源已通过GitHub读取，blob为0034fae799b6e8ca2d0df271f46037204957b067。权重只复制和哈希，使用既有LFS。临时重复导出未保留，唯一原件未删除。